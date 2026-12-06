package app.pulse.android

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp
import java.net.URI

@Composable
internal fun AnuxeveLegalLinks(
    gateway: String,
    checkoutPolicy: String? = null,
    isCurrent: () -> Boolean = { true },
) {
    if (checkoutPolicy != null && !Regex("[a-f0-9]{64}").matches(checkoutPolicy)) return
    val base = remember(gateway) {
        runCatching { URI(gateway) }.getOrNull()?.takeIf {
            it.scheme.equals("https", ignoreCase = true) && !it.host.isNullOrBlank() &&
                !it.host.equals("offline.pulse.unconfigured", ignoreCase = true) &&
                it.rawUserInfo == null && it.rawQuery == null && it.rawFragment == null &&
                it.rawPath == it.path && it.normalize().path == it.path
        }
    } ?: return
    val open = LocalUriHandler.current
    var failed by remember(base, checkoutPolicy) { mutableStateOf(false) }
    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
        TextButton(onClick = {
            failed = false
            if (!isCurrent()) {
                failed = true
                return@TextButton
            }
            try { open.openUri(base.toASCIIString().trimEnd('/') + "/legal" + (checkoutPolicy?.let { "?checkout=$it" } ?: "")) }
            catch (_: IllegalArgumentException) { failed = true }
        }) { Text("Terms & Policies ↗") }
        if (failed) Text("Couldn’t open Terms & Policies.", color = MaterialTheme.colorScheme.error)
    }
}
