package app.pulse.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp

/** A local, in-context failure. An action is always the caller's exact recovery operation;
 * displaying a notice does not read, retry, send, or dismiss anything. */
@Composable
fun PulseRecoveryNotice(
    message: String,
    actionLabel: String,
    onAction: () -> Unit,
    modifier: Modifier = Modifier,
    pinnedDark: Boolean = false,
) {
    if (message.isBlank()) return
    val scheme = MaterialTheme.colorScheme
    val theme = LocalPulseUiTheme.current
    val raised = LocalPulseHighContrast.current
    val dark = pinnedDark || scheme.surface.luminance() < .4f
    val roles = theme.seasonControls(dark, raised)
    // Opaque rather than blending over a sender's wallpaper or a bright attachment.
    val plate = when {
        roles != null -> theme.pageBase(dark)
        pinnedDark -> Color(0xFF232123)
        else -> scheme.errorContainer
    }
    val ink = pulseInkOnAccent(plate)
    val signal = roles?.danger ?: if (pinnedDark) Color(0xFFFFB4BF) else scheme.onErrorContainer
    val action = roles?.action ?: if (pinnedDark) Color(0xFFFFFFFF) else scheme.onErrorContainer
    Surface(
        modifier = modifier.fillMaxWidth(),
        shape = RoundedCornerShape(14.dp),
        color = plate,
        contentColor = ink,
        border = BorderStroke(if (raised) 2.dp else 1.dp, signal.copy(alpha = if (raised) 1f else .46f)),
    ) {
        Column(Modifier.padding(start = 12.dp, end = 8.dp, top = 10.dp, bottom = 2.dp)) {
            Row(verticalAlignment = Alignment.Top, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(PulseIcons.Alert, contentDescription = null, tint = signal, modifier = Modifier.size(19.dp))
                Text(message, color = ink, style = MaterialTheme.typography.bodyMedium,
                    modifier = Modifier.weight(1f).semantics { liveRegion = LiveRegionMode.Polite })
            }
            // A separate action line leaves the recovery reachable on small widths and at large type.
            TextButton(onClick = onAction, modifier = Modifier.align(Alignment.End).heightIn(min = 48.dp)) {
                Text(actionLabel, color = action, style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}
