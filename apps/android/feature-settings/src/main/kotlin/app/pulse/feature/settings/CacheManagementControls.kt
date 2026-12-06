package app.pulse.feature.settings

import android.text.format.Formatter
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import java.util.concurrent.atomic.AtomicBoolean

/** Only disposable, process-wide Coil cache entries are affected. */
@Composable
fun CacheManagementControls(viewModel: SettingsViewModel = hiltViewModel()) {
    val context = LocalContext.current
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val space by viewModel.footprint.collectAsStateWithLifecycle()
    val busy by viewModel.imageCacheClearing.collectAsStateWithLifecycle()
    val generation by viewModel.imageCacheGeneration.collectAsStateWithLifecycle()
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val owner by viewModel.viewerId.collectAsStateWithLifecycle()
    var confirmation by remember(lifecycle, viewModel, owner) { mutableStateOf<AtomicBoolean?>(null) }
    var result by remember(lifecycle, viewModel, owner) { mutableStateOf<String?>(null) }
    var foreground by remember(lifecycle, viewModel, owner) { mutableStateOf(AtomicBoolean(true)) }
    fun isResumed() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)

    DisposableEffect(lifecycle, viewModel, owner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE) {
                foreground.set(false)
                foreground = AtomicBoolean(true)
                confirmation = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); foreground.set(false); confirmation = null }
    }
    LaunchedEffect(viewModel, phase, generation) {
        if (phase.isAtLeast(Lifecycle.State.RESUMED)) viewModel.refreshFootprint()
    }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Image cache", style = MaterialTheme.typography.titleSmall)
        if (busy) {
            Text("Clearing and measuring image cache…",
                modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                style = MaterialTheme.typography.bodyMedium)
        } else {
            fun usage(bytes: Long?, disabled: Boolean): String = when {
                disabled -> "Off"
                bytes != null -> Formatter.formatShortFileSize(context, bytes)
                else -> "Not measured"
            }
            Text("On disk: " + usage(space.imageCacheBytes, space.imageDiskDisabled),
                style = MaterialTheme.typography.bodyMedium)
            Text("In memory: " + usage(space.imageMemoryBytes, space.imageMemoryDisabled),
                style = MaterialTheme.typography.bodyMedium)
        }
        Text("Clears disposable images for this app on this device. Chats, drafts, and saved attachments stay.",
            style = MaterialTheme.typography.bodySmall)
        TextButton(enabled = !busy && phase.isAtLeast(Lifecycle.State.RESUMED) && space.imageCacheConfigured != false,
            onClick = { if (isResumed()) confirmation = foreground }) { Text("Clear image cache") }
        TextButton(enabled = !busy && phase.isAtLeast(Lifecycle.State.RESUMED), onClick = {
            if (isResumed()) { result = null; viewModel.refreshFootprint() }
        }) { Text("Measure again") }
        result?.let { Text(it, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
            style = MaterialTheme.typography.bodySmall) }
    }
    val reviewed = confirmation
    if (reviewed != null && isResumed()) AlertDialog(
        onDismissRequest = { confirmation = null },
        title = { Text("Clear image cache?") },
        text = { Text("Images may reload from the network. Saved attachments, drafts, and messages are kept.") },
        confirmButton = {
            TextButton(enabled = !busy, onClick = {
                val sameOwner = viewModel.viewerId.value == owner
                val confirmed = confirmation === reviewed && foreground === reviewed
                confirmation = null
                if (!confirmed || !sameOwner || !isResumed() || busy) return@TextButton
                result = null
                viewModel.clearImageCache(
                    stillAuthorized = { reviewed.get() && viewModel.viewerId.value == owner },
                ) { status ->
                    if (foreground === reviewed && isResumed() && viewModel.viewerId.value == owner) {
                        result = when (status) {
                            SettingsViewModel.ImageCacheClearResult.Cleared -> "Image cache cleared."
                            SettingsViewModel.ImageCacheClearResult.Refilled -> "Some images were cached again after clearing."
                            SettingsViewModel.ImageCacheClearResult.Unmeasured -> "Cleared, but remaining cache usage couldn’t be measured."
                            SettingsViewModel.ImageCacheClearResult.Unconfirmed -> "Couldn’t confirm that the entire image cache was cleared."
                            SettingsViewModel.ImageCacheClearResult.NotConfigured -> "There’s no image cache configured to clear."
                        }
                    }
                }
            }) { Text("Clear image cache") }
        },
        dismissButton = { TextButton(onClick = { confirmation = null }) { Text("Cancel") } },
    )
}
