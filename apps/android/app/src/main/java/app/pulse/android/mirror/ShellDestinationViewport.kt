package app.pulse.android.mirror

import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.union
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Dp

/** Measured dock already includes bottom navigation. Take the largest occluding edge, never add them. */
internal fun destinationInsets(bars: WindowInsets, keyboard: WindowInsets, dockBottomPx: Int): WindowInsets =
    bars.union(keyboard).union(WindowInsets(bottom = dockBottomPx.coerceAtLeast(0)))

@Composable
internal fun Modifier.shellDestinationViewport(dockFootprint: Dp?): Modifier {
    val dockBottomPx = with(LocalDensity.current) { dockFootprint?.roundToPx() ?: 0 }
    return windowInsetsPadding(destinationInsets(mirrorViewportBars(), WindowInsets.ime, dockBottomPx))
}
