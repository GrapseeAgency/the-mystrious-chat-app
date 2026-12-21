package app.pulse.android.mirror

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/** Steady slot map while resizing, focusing an editor, changing type or returning to a signed post. */
internal object ReaderVisiblePost {
    const val LeadingSlot = 1
    fun viewportIndex(indexForPostsOnly: Int): Int = indexForPostsOnly.coerceAtLeast(0) + LeadingSlot
    fun nearEnd(lastVisibleViewportIndex: Int, numberOfPosts: Int): Boolean =
        numberOfPosts > 0 && lastVisibleViewportIndex >= LeadingSlot &&
            lastVisibleViewportIndex >= viewportIndex(numberOfPosts - 2)
}

/** Feed chrome and its inline writer scroll together. The signed post rows remain keyed by the caller. */
@Composable
internal fun UpdatesReaderViewport(
    list: LazyListState,
    dockEdge: Dp?,
    showWriteShortcut: Boolean,
    modifier: Modifier = Modifier,
    header: @Composable () -> Unit,
    rows: LazyListScope.() -> Unit,
    shortcut: @Composable BoxScope.() -> Unit,
) {
    Box(modifier.fillMaxSize().shellDestinationViewport(dockEdge).nativePhoneStage()) {
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            state = list,
            contentPadding = PaddingValues(bottom = if (showWriteShortcut) 70.dp else 12.dp),
        ) {
            item(key = "pulse:updates-reading-chrome") { Column(Modifier.fillMaxWidth()) { header() } }
            rows()
        }
        if (showWriteShortcut) shortcut()
    }
}
