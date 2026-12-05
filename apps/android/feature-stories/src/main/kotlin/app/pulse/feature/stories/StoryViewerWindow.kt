package app.pulse.feature.stories

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.model.FeedPage
import app.pulse.domain.model.StoryViewer
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.isActive

/** Polls only the visible page; an unconfirmed response never retains identities. */
@Composable
fun StoryViewerWindow(storyId: String, account: PulseRepository, ownerEpoch: String, owns: () -> Boolean) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val authorized by rememberUpdatedState(owns)
    var cursor by remember(storyId, ownerEpoch) { mutableStateOf<String?>(null) }
    var page by remember(storyId, ownerEpoch) { mutableStateOf<FeedPage<StoryViewer>?>(null) }
    var error by remember(storyId, ownerEpoch) { mutableStateOf<String?>(null) }
    var retry by remember(storyId, ownerEpoch) { mutableIntStateOf(0) }

    LaunchedEffect(storyId, ownerEpoch, account, lifecycle, cursor, retry) {
        val pageCursor = cursor
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try {
                while (isActive && authorized()) {
                    val result = account.storyViewerWindow(storyId, pageCursor)
                    currentCoroutineContext().ensureActive()
                    if (!authorized() || pageCursor != cursor) break
                    result.fold(onSuccess = { page = it; error = null }, onFailure = {
                        page = null
                        error = "Viewers could not be confirmed. Refresh to retry."
                    })
                    delay(5_000)
                }
            } finally {
                if (cursor == pageCursor) page = null
            }
        }
    }

    Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
        val shown = page
        if (shown == null) {
            Text(error ?: "Loading viewers…", color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (error != null) TextButton(onClick = { error = null; retry++ }) { Text("Retry viewers") }
        } else if (shown.items.isEmpty()) {
            Text(if (cursor == null) "No shared views yet" else "No visible viewers on this page")
        } else {
            LazyColumn(Modifier.fillMaxWidth().heightIn(max = 330.dp)) {
                items(shown.items, key = { it.userId }) { item ->
                    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text(item.name, Modifier.weight(1f))
                        item.username?.takeIf { it.isNotBlank() }?.let { Text("@$it", color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    }
                }
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            if (cursor != null) TextButton(onClick = { page = null; error = null; cursor = null }) { Text("First page") }
            shown?.nextCursor?.takeIf { shown?.hasMore == true }?.let { next ->
                TextButton(onClick = { page = null; error = null; cursor = next }) { Text("Next page") }
            }
        }
    }
}
