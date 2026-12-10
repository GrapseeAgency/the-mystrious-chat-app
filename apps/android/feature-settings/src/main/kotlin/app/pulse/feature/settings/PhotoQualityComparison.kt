package app.pulse.feature.settings

import android.content.ContentResolver
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Rect
import android.net.Uri
import android.util.Base64
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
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
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.ui.media.ChatPhotoQuality
import app.pulse.ui.media.ImagePreparation
import java.text.NumberFormat
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private data class EncodedPlate(val bytes: Int, val width: Int, val height: Int, val detail: ImageBitmap)
private data class PlatePair(val saved: EncodedPlate, val other: EncodedPlate)

private val ChatPhotoQuality.plateLabel: Int get() = when (this) {
    ChatPhotoQuality.SAVER -> R.string.photo_plate_saver
    ChatPhotoQuality.BALANCED -> R.string.photo_plate_balanced
    ChatPhotoQuality.DETAIL -> R.string.photo_plate_detail
}

/** Only the packaged original goes through the ordinary gallery-photo encoder. No picker or network. */
private suspend fun encodePlate(context: Context, quality: ChatPhotoQuality): EncodedPlate = withContext(Dispatchers.Default) {
    val uri = Uri.Builder().scheme(ContentResolver.SCHEME_ANDROID_RESOURCE).authority(context.packageName)
        .appendPath(R.raw.settings_photo_calibration.toString()).build()
    val encoded = ImagePreparation.imageToDataUrl(context, uri, chat = quality).getOrThrow()
    currentCoroutineContext().ensureActive()
    val prefix = "data:image/jpeg;base64,"
    require(encoded.startsWith(prefix))
    val bytes = Base64.decode(encoded.substring(prefix.length), Base64.DEFAULT)
    val full = requireNotNull(BitmapFactory.decodeByteArray(bytes, 0, bytes.size))
    try {
        val w = full.width; val h = full.height
        require(w in 8..quality.maxEdge && h in 8..quality.maxEdge)
        val x = w * 3 / 8; val y = h / 4; val cw = w / 4; val ch = h / 2
        val detail = Bitmap.createBitmap(cw, ch, Bitmap.Config.ARGB_8888)
        Canvas(detail).drawBitmap(full, Rect(x, y, x + cw, y + ch), Rect(0, 0, cw, ch), null)
        currentCoroutineContext().ensureActive()
        EncodedPlate(bytes.size, w, h, detail.asImageBitmap())
    } finally { full.recycle() }
}

@Composable
fun SettingsPhotoQualityComparison(owner: String?, savedQuality: String) {
    key(owner, savedQuality) { PlateComparison(ChatPhotoQuality.from(savedQuality)) }
}

@Composable
private fun PlateComparison(saved: ChatPhotoQuality) {
    val context = LocalContext.current.applicationContext
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    val alternatives = remember(saved) { ChatPhotoQuality.entries.filter { it != saved } }
    var other by remember { mutableStateOf(alternatives.first()) }
    var expanded by remember { mutableStateOf(false) }
    var viewOther by remember { mutableStateOf(false) }
    var foreground by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var request by remember { mutableStateOf<Any?>(null) }
    var job by remember { mutableStateOf<Job?>(null) }
    var pair by remember { mutableStateOf<PlatePair?>(null) }
    var failed by remember { mutableStateOf(false) }
    fun invalidate() {
        request = null; job?.cancel(); job = null; pair = null; failed = false; viewOther = false
    }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) foreground = true
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP || event == Lifecycle.Event.ON_DESTROY) {
                foreground = false; expanded = false; invalidate()
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); invalidate() }
    }
    val current = stringResource(saved.plateLabel); val candidateName = stringResource(other.plateLabel)
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        TextButton(onClick = { invalidate(); expanded = !expanded }, enabled = foreground) {
            Text(stringResource(if (expanded) R.string.photo_plate_close else R.string.photo_plate_open))
        }
        if (expanded) {
            Text(stringResource(R.string.photo_plate_explain, current), style = MaterialTheme.typography.bodySmall)
            Text(stringResource(R.string.photo_plate_choose), style = MaterialTheme.typography.labelLarge)
            Column(Modifier.selectableGroup()) {
                alternatives.forEach { candidate ->
                    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp)
                        .selectable(other == candidate, role = Role.RadioButton) {
                            if (other != candidate) { invalidate(); other = candidate }
                        }, verticalAlignment = Alignment.CenterVertically) {
                        RadioButton(selected = other == candidate, onClick = null)
                        Text(stringResource(candidate.plateLabel), Modifier.padding(start = 10.dp))
                    }
                }
            }
            val result = pair
            if (result == null) {
                val busy = request != null && !failed
                Button(enabled = foreground && !busy, onClick = {
                    if (!expanded || !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) return@Button
                    invalidate()
                    val ticket = Any(); val choice = other; request = ticket
                    fun currentRequest() = request === ticket && expanded && other == choice && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
                    job = scope.launch {
                        try {
                            val first = encodePlate(context, saved)
                            currentCoroutineContext().ensureActive()
                            val second = encodePlate(context, choice)
                            if (currentRequest()) pair = PlatePair(first, second)
                        } catch (cancelled: CancellationException) { throw cancelled }
                        catch (_: Exception) { if (currentRequest()) failed = true }
                    }
                }) { Text(stringResource(if (busy) R.string.photo_plate_working else if (failed) R.string.photo_plate_retry else R.string.photo_plate_compare)) }
                if (failed) Text(stringResource(R.string.photo_plate_failed), style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
            } else {
                Column(Modifier.semantics { liveRegion = LiveRegionMode.Polite }) {
                    PlateMetric(stringResource(R.string.photo_plate_saved, current), result.saved)
                    PlateMetric(stringResource(R.string.photo_plate_alternate, candidateName), result.other)
                }
                val visibleName = if (viewOther) candidateName else current
                Text(stringResource(R.string.photo_plate_detail_label, visibleName), style = MaterialTheme.typography.labelLarge)
                Image((if (viewOther) result.other else result.saved).detail, contentDescription = stringResource(R.string.photo_plate_art_description),
                    modifier = Modifier.fillMaxWidth().heightIn(max = 160.dp), contentScale = ContentScale.Fit)
                TextButton(onClick = { viewOther = !viewOther }) {
                    Text(stringResource(R.string.photo_plate_show, if (viewOther) current else candidateName))
                }
            }
        }
    }
}

@Composable
private fun PlateMetric(label: String, result: EncodedPlate) {
    val bytes = NumberFormat.getIntegerInstance().format(result.bytes)
    Text(stringResource(R.string.photo_plate_metric, label, result.width, result.height, bytes),
        style = MaterialTheme.typography.bodySmall)
}
