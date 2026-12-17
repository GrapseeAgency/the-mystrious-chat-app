package app.pulse.android

import android.content.Context
import android.content.pm.PackageManager
import android.content.res.AssetManager
import android.graphics.BitmapFactory
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import java.io.ByteArrayOutputStream
import java.security.MessageDigest
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONArray
import org.json.JSONObject
import org.json.JSONTokener

private const val TREE_ASSETS = "offline_trees/v1"
private const val TREE_MANIFEST_LIMIT = 48 * 1024
private const val TREE_IMAGE_LIMIT = 256_000
private const val TREE_IMAGE_SIDE_LIMIT = 1_152
private val treeSpeciesOrder = listOf("blossom", "magnolia", "wisteria", "maple")
private val treeStageOrder = listOf("early", "juvenile", "spring", "summer", "autumn", "winter")
private val treeDigestPattern = Regex("[0-9a-f]{64}")

private data class TreeSample(
    val stage: String,
    val label: String,
    val file: String,
    val width: Int,
    val height: Int,
    val bytes: Int,
    val sha256: String,
    val sourceSha256: String,
    val frame: Int,
    val scene: String,
    val camera: String,
)

private data class TreeSpecies(
    val id: String,
    val label: String,
    val specimen: String,
    val samples: List<TreeSample>,
)

private sealed interface TreeLoad<out T> {
    data object Loading : TreeLoad<Nothing>
    data object Unavailable : TreeLoad<Nothing>
    data class Ready<T>(val value: T) : TreeLoad<T>
}

private suspend fun AssetManager.readTreeAsset(file: String, limit: Int): ByteArray =
    open("$TREE_ASSETS/$file", AssetManager.ACCESS_STREAMING).use { input ->
        val output = ByteArrayOutputStream(minOf(limit, 8_192))
        val buffer = ByteArray(4_096)
        while (true) {
            currentCoroutineContext().ensureActive()
            val count = input.read(buffer)
            if (count < 0) break
            check(count in 1..(limit - output.size()))
            output.write(buffer, 0, count)
        }
        output.toByteArray()
    }

private fun JSONObject.exactKeys(vararg expected: String) {
    check(keys().asSequence().toSet() == expected.toSet())
}

private fun JSONObject.treeString(key: String, limit: Int): String =
    (get(key) as? String ?: error("Invalid tree text")).also {
        check(it.length in 1..limit && it == it.trim() && it.none { character -> character.isISOControl() })
    }

private fun JSONObject.treeInt(key: String, range: IntRange): Int =
    (get(key) as? Int ?: error("Invalid tree number")).also { check(it in range) }

private fun JSONObject.treeDigest(key: String): String =
    treeString(key, 64).also { check(treeDigestPattern.matches(it)) }

private fun JSONArray.treeObject(index: Int): JSONObject = get(index) as? JSONObject
    ?: error("Invalid tree data")

private fun readTreeManifest(bytes: ByteArray): List<TreeSpecies> {
    val text = bytes.decodeToString(throwOnInvalidSequence = true)
    check('\u0000' !in text)
    val source = JSONTokener(text)
    val manifest = source.nextValue() as? JSONObject ?: error("Invalid tree manifest")
    check(source.nextClean() == '\u0000')
    manifest.exactKeys("version", "species")
    manifest.treeInt("version", 1..1)
    val species = manifest.get("species") as? JSONArray ?: error("Invalid tree species")
    check(species.length() == treeSpeciesOrder.size)
    return treeSpeciesOrder.mapIndexed { index, requiredId ->
        val item = species.treeObject(index)
        item.exactKeys("id", "label", "specimen", "samples")
        val id = item.treeString("id", 24).also { check(it == requiredId) }
        val samples = item.get("samples") as? JSONArray ?: error("Invalid tree samples")
        check(samples.length() == treeStageOrder.size)
        val entries = treeStageOrder.mapIndexed { stageIndex, requiredStage ->
            val sample = samples.treeObject(stageIndex)
            sample.exactKeys("stage", "label", "file", "width", "height", "bytes", "sha256",
                "source_sha256", "frame", "scene", "camera")
            val stage = sample.treeString("stage", 16).also { check(it == requiredStage) }
            val file = sample.treeString("file", 64).also { check(it == "$id-$stage.webp") }
            TreeSample(stage, sample.treeString("label", 100), file,
                sample.treeInt("width", 1..TREE_IMAGE_SIDE_LIMIT),
                sample.treeInt("height", 1..TREE_IMAGE_SIDE_LIMIT),
                sample.treeInt("bytes", 1..TREE_IMAGE_LIMIT),
                sample.treeDigest("sha256"), sample.treeDigest("source_sha256"),
                sample.treeInt("frame", 1..1_000_000), sample.treeString("scene", 160),
                sample.treeString("camera", 160))
        }
        check(entries.map { it.sourceSha256 }.distinct().size == 1)
        TreeSpecies(id, item.treeString("label", 64), item.treeString("specimen", 100), entries)
    }
}

private fun ByteArray.treeSha256(): String {
    val digits = "0123456789abcdef"
    val hash = MessageDigest.getInstance("SHA-256").digest(this)
    return buildString(64) {
        for (byte in hash) {
            val value = byte.toInt() and 0xff
            append(digits[value ushr 4])
            append(digits[value and 15])
        }
    }
}

private suspend fun AssetManager.loadTreeImage(sample: TreeSample): ImageBitmap {
    val bytes = readTreeAsset(sample.file, sample.bytes)
    check(bytes.size == sample.bytes && bytes.treeSha256() == sample.sha256)
    val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    BitmapFactory.decodeByteArray(bytes, 0, bytes.size, bounds)
    check(bounds.outMimeType == "image/webp" && bounds.outWidth == sample.width && bounds.outHeight == sample.height)
    currentCoroutineContext().ensureActive()
    val bitmap = checkNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size,
        BitmapFactory.Options().apply { inScaled = false }))
    if (bitmap.width != sample.width || bitmap.height != sample.height) {
        bitmap.recycle()
        error("Unexpected tree image dimensions")
    }
    return bitmap.asImageBitmap()
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
internal fun OfflineTreeGallery(onClose: () -> Unit) {
    val context = LocalContext.current.applicationContext
    val assets = context.assets
    val decoder = remember(assets) { Mutex() }
    var catalog by remember(assets) { mutableStateOf<TreeLoad<List<TreeSpecies>>>(TreeLoad.Loading) }
    var speciesIndex by rememberSaveable { mutableIntStateOf(0) }
    var sampleIndex by rememberSaveable { mutableIntStateOf(0) }
    var showSource by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(context) {
        catalog = try {
            val species = withContext(Dispatchers.IO) {
                check(context.packageName in setOf("app.pulse.chat.demo", "app.pulse.chat.demo.debug"))
                check(context.checkCallingOrSelfPermission(android.Manifest.permission.INTERNET) == PackageManager.PERMISSION_DENIED)
                readTreeManifest(assets.readTreeAsset("manifest.json", TREE_MANIFEST_LIMIT))
            }
            TreeLoad.Ready(species)
        } catch (failure: CancellationException) {
            throw failure
        } catch (_: Exception) {
            TreeLoad.Unavailable
        }
    }
    Dialog(onDismissRequest = onClose, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(
                Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding()
                    .verticalScroll(rememberScrollState()).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                TextButton(onClick = onClose) { Text("Back to profile") }
                Text("Tree gallery", Modifier.semantics { heading() }, style = MaterialTheme.typography.headlineSmall)
                Text("Six stills show early growth and four mature seasons for each tree. The views use the source cameras and may differ in scale. This is not live growth.",
                    style = MaterialTheme.typography.bodyMedium)
                when (val result = catalog) {
                    TreeLoad.Loading -> TreeStatus("Reading the offline gallery…")
                    TreeLoad.Unavailable -> TreeStatus("The verified tree gallery is unavailable in this install.")
                    is TreeLoad.Ready -> {
                        val speciesList = result.value
                        val currentSpeciesIndex = speciesIndex.coerceIn(speciesList.indices)
                        val species = speciesList[currentSpeciesIndex]
                        val currentSampleIndex = sampleIndex.coerceIn(species.samples.indices)
                        val sample = species.samples[currentSampleIndex]
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            speciesList.forEachIndexed { index, tree ->
                                FilterChip(selected = index == currentSpeciesIndex, onClick = {
                                    if (speciesIndex != index) {
                                        speciesIndex = index; sampleIndex = 0; showSource = false
                                    }
                                }, label = { Text(tree.label) })
                            }
                        }
                        Text(species.specimen, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleLarge)
                        val phase = when (sample.stage) {
                            "early" -> "Early growth"
                            "juvenile" -> "Juvenile growth"
                            else -> "Mature " + sample.stage
                        }
                        TreeStatus("$phase: ${sample.label} · ${currentSampleIndex + 1} of ${species.samples.size}")
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            OutlinedButton(enabled = currentSampleIndex > 0, onClick = {
                                sampleIndex = currentSampleIndex - 1; showSource = false
                            }) { Text("Previous sample") }
                            OutlinedButton(enabled = currentSampleIndex < species.samples.lastIndex, onClick = {
                                sampleIndex = currentSampleIndex + 1; showSource = false
                            }) { Text("Next sample") }
                        }
                        CurrentTreeImage(assets, decoder, species, sample)
                        TextButton(onClick = { showSource = !showSource }) {
                            Text(if (showSource) "Hide source details" else "Show source details")
                        }
                        if (showSource) {
                            Text("Blender frame ${sample.frame}\nScene: ${sample.scene}\nCamera: ${sample.camera}",
                                style = MaterialTheme.typography.bodySmall)
                            Text("Master SHA-256: ${sample.sourceSha256}", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun TreeStatus(message: String) {
    Text(message, Modifier.semantics { liveRegion = LiveRegionMode.Polite },
        style = MaterialTheme.typography.bodyMedium)
}

@Composable
private fun CurrentTreeImage(assets: AssetManager, decoder: Mutex, species: TreeSpecies, sample: TreeSample) {
    // Reset synchronously on selection. A late decode can only complete its old state.
    var image by remember(assets, sample) { mutableStateOf<TreeLoad<ImageBitmap>>(TreeLoad.Loading) }
    LaunchedEffect(assets, sample) {
        image = try {
            val bitmap = withContext(Dispatchers.IO) { decoder.withLock { assets.loadTreeImage(sample) } }
            TreeLoad.Ready(bitmap)
        } catch (failure: CancellationException) {
            throw failure
        } catch (_: Exception) {
            TreeLoad.Unavailable
        }
    }
    when (val result = image) {
        TreeLoad.Loading -> TreeStatus("Loading the selected tree still…")
        TreeLoad.Unavailable -> TreeStatus("This selected tree still could not be verified.")
        is TreeLoad.Ready -> Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
            Image(bitmap = result.value, contentDescription = "${species.specimen}: ${sample.label}",
                modifier = Modifier.fillMaxWidth().heightIn(max = 480.dp),
                contentScale = ContentScale.Fit)
        }
    }
}
