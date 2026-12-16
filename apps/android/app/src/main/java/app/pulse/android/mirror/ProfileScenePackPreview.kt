package app.pulse.android.mirror

import androidx.compose.foundation.Canvas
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
    marks.forEach { paint ->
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
    var stored by remember { mutableStateOf<PrivateScenePackReceipt?>(null) }
    var pending by remember { mutableStateOf<PrivateScenePackWrite?>(null) }
    var command by remember { mutableStateOf<Any?>(null) }
    var status by remember { mutableStateOf<String?>(null) }
    var deleteReview by remember { mutableStateOf<Long?>(null) }
    var openedSaved by remember { mutableStateOf(false) }

    fun clearRecipe() {
        source = ""; pack = null; problem = null; pan = 0f; compare = false; openedSaved = false
    }

    fun observe(next: PrivateScenePackReceipt?, request: PrivateScenePackWrite?) {
        val previous = stored
        stored = next
        if (request != null && next?.confirms(request) == true) {
            pending = null
            if (request.recipe == null) {
                if (openedSaved) clearRecipe()
                status = "Saved private pack deleted."
            } else {
                source = request.recipe
                openedSaved = true
                status = "Saved to your account only."
            }
        } else if (request != null && next != null && next.revision != request.expectedRevision) {
            pending = null
            status = "The pack changed elsewhere. Review the current saved pack before trying again."
        } else if (request != null && next != null && request.recipe != null && !next.canSave) {
            pending = null
            status = "Private saving is unavailable. Nothing was confirmed."
        } else if (request != null) {
            status = "Change not confirmed. Refresh or retry the same request."
        } else if (next?.canSave == true) {
            status = null
        } else {
            status = if (next?.hasPack == true) "Saved pack inactive. You can still delete it."
            else "Private storage isn’t available; eligible owners can still preview locally."
        }
        if (openedSaved && (next?.canSave != true || (request == null && next?.pack?.recipe != previous?.pack?.recipe))) {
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
                if (valid()) {
                    stored = null
                    if (openedSaved) clearRecipe()
                    status = if (pending == null) "Couldn’t read your saved pack. Refresh to confirm."
                    else "Change not confirmed. Refresh or retry the same request."
                }
            } finally { if (command === id) command = null }
        }
    }

    LaunchedEffect(account, subject) { runCommand() }

    val localPreview = scenePreviewAllowed || stored?.canSave == true
    val editing = command == null && pending == null
    Text("Private scene pack", style = MaterialTheme.typography.titleMedium)
    Text("Save stores one pack on your account only. It never appears on your profile or to connections.",
        style = MaterialTheme.typography.bodySmall)
    val snapshot = stored
    if (snapshot?.hasPack == true) {
        if (snapshot.pack != null && editing) {
            TextButton(onClick = {
                val saved = snapshot.pack ?: return@TextButton
                if (current() && stored == snapshot && command == null && pending == null) {
                    source = saved.recipe; pack = parseScenePack(saved.recipe)
                    openedSaved = true; pan = 0f; compare = false; problem = null
                }
            }) { Text("Open saved pack") }
        }
        TextButton(enabled = editing && snapshot.canDelete, onClick = {
            if (current() && stored == snapshot) deleteReview = snapshot.revision
        }) { Text("Delete saved pack") }
    }
    if (localPreview) {
        Text("Paste a Scene Pack v1 recipe to preview it. Edits stay here until you press Save private pack.",
            style = MaterialTheme.typography.bodySmall)
        OutlinedTextField(
            value = source, onValueChange = { text ->
                if (text.length <= PackLimit) { source = text; problem = null; pack = null; openedSaved = false }
                else problem = "Paste no more than 1,536 ASCII characters."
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
                try {
                    pack = parseScenePack(source)
                    pan = 0f; compare = false; problem = null
                } catch (invalid: ScenePackFormat) {
                    pack = null; problem = invalid.message
                }
            }, enabled = editing && source.isNotBlank()) { Text("Preview pack") }
            TextButton(onClick = ::clearRecipe,
                enabled = editing && (source.isNotEmpty() || problem != null)) { Text("Clear recipe") }
        }
        problem?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
        pack?.let { design ->
            Box(Modifier.fillMaxWidth().height(204.dp).clip(RoundedCornerShape(16.dp))) {
                key(design.setting, design.atmosphere) {
                    AnuxeveProfileScene(theme = design.setting, atmosphere = design.atmosphere)
                }
                if (!compare) ScenePackPaint(design, pan, Modifier.matchParentSize())
            }
            Text(if (compare) "Unchanged base scene" else "Recipe painted over the live local-time scene", style = MaterialTheme.typography.bodySmall)
            TextButton(onClick = { compare = !compare }) { Text(if (compare) "Show recipe" else "Compare base scene") }
            if (!compare) {
                Text("Pan pack layers", style = MaterialTheme.typography.labelMedium)
                Slider(pan, onValueChange = { pan = it }, valueRange = -1f..1f,
                    modifier = Modifier.fillMaxWidth().semantics { contentDescription = "Pan pack layers" })
            }
            if (snapshot?.canSave == true) {
                val canonical = design.canonicalRecipe()
                Button(onClick = {
                    if (current() && stored == snapshot && editing) {
                        runCommand(PrivateScenePackWrite(UUID.randomUUID().toString(), snapshot.revision, canonical))
                    }
                }, enabled = editing && canonical != snapshot.pack?.recipe) {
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
    TextButton(onClick = onClose, enabled = command == null) { Text("Close pack editor") }

    deleteReview?.let { reviewed ->
        AlertDialog(onDismissRequest = { deleteReview = null },
            title = { Text("Delete saved private pack?") },
            text = { Text("This removes it from your account across devices. Your displayed profile scene won’t change.") },
            dismissButton = { TextButton(onClick = { deleteReview = null }) { Text("Keep pack") } },
            confirmButton = {
                TextButton(onClick = {
                    deleteReview = null
                    val latest = stored
                    if (current() && editing && latest != null && latest.revision == reviewed && latest.canDelete) {
                        runCommand(PrivateScenePackWrite(UUID.randomUUID().toString(), reviewed, null))
                    }
                }) { Text("Delete saved pack") }
            })
    }
}

@Composable
private fun ScenePackPaint(design: PrivateScenePack, pan: Float, modifier: Modifier) {
    Canvas(modifier) {
        if (size.minDimension <= 0f) return@Canvas
        fun pigment(rgb: Int, amount: Float) = Color(0xFF000000.toInt() or rgb).copy(alpha = amount)
        if (design.washOpacity > 0) drawRect(pigment(design.wash, design.washOpacity / 100f))
        design.marks.forEach { mark ->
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
