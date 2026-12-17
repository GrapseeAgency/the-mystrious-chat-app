package app.pulse.android

import android.content.Context
import androidx.compose.runtime.Composable

/** The connected package does not compile or package any demo identity or fixture. */
internal object OfflineDemoMode {
    const val enabled = false
    suspend fun prepare(context: Context): DemoIdentity = error("Offline demo route is not available")
    @Composable fun Entry(session: SessionViewModel) = Unit
    @Composable fun LocalStories(close: () -> Unit) = Unit
    @Composable fun LocalProfile(
        active: Boolean,
        openSettings: () -> Unit,
        leaveDemo: () -> Unit,
        editRequested: Boolean,
        onEditRequestConsumed: () -> Unit,
    ) = Unit
    @Composable fun LocalEffects(close: () -> Unit) = Unit
}
