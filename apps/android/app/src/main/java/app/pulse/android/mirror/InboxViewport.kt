package app.pulse.android.mirror

import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.displayCutout
import androidx.compose.foundation.layout.ime
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.systemBars
import androidx.compose.foundation.layout.union
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalDensity

/** Native shell and Inbox search both use real system/IME insets. */
@Composable
internal fun mirrorViewportBars(): WindowInsets =
    WindowInsets.systemBars.union(WindowInsets.displayCutout)

@Composable
internal fun mirrorViewportImeOpen(): Boolean {
    val density = LocalDensity.current
    return WindowInsets.ime.getBottom(density) > WindowInsets.navigationBars.getBottom(density)
}


/** The visible Inbox search visit owns input, even if its lazy header is momentarily off screen.
 * Request identity and the visit are both required; no-op for other native entry paths. */
internal class InboxSearchFocusGate {
    class Visit internal constructor(internal val release: () -> Unit)
    private data class Pending(val request: Any, val visit: Visit?)
    private var visible: Visit? = null
    private var pending: Pending? = null

    fun bind(release: () -> Unit): Visit = Visit(release).also { visible = it }

    fun unbind(visit: Visit) {
        if (visible === visit) visible = null
    }

    fun arm(request: Any, fromSearch: Boolean) {
        pending = if (fromSearch) Pending(request, visible) else null
    }

    fun commit(request: Any, searchVisible: Boolean): Boolean {
        val handoff = pending?.takeIf { it.request === request } ?: return true
        val visit = handoff.visit ?: return false
        if (!searchVisible || visible !== visit) return false
        pending = null
        visit.release()
        return true
    }

    fun cancel(request: Any) {
        if (pending?.request === request) pending = null
    }
}
