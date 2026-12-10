package app.pulse.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.protocol.ProfileAvatarPalette

/** Owner-only, local proof of the editor's fallback; no photo reference enters this component. */
@Composable
fun ProfileInitialsProof(
    savedName: String, savedColor: String, draftName: String, draftColor: String,
    available: () -> Boolean, restoreSavedColor: () -> Unit, initials: (String) -> String,
    ink: Color = MaterialTheme.colorScheme.onSurface,
    avatar: @Composable (String,String) -> Unit,
) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    fun ready() = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && available()
    val active = phase.isAtLeast(Lifecycle.State.RESUMED) && ready()
    var open by remember(active, savedName, savedColor) { mutableStateOf(false) }
    if (!active) return
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        TextButton(enabled = active, onClick = { if (ready()) open = !open }) {
            Text(stringResource(if (open) R.string.profile_initials_close else R.string.profile_initials_open), color = ink)
        }
        if (!open) return@Column
        Text(stringResource(R.string.profile_initials_explanation), style = MaterialTheme.typography.bodySmall, color = ink)
        val name = draftName.trim()
        ProofRow(stringResource(R.string.profile_initials_saved), savedName, savedColor, ink, initials, avatar)
        when {
            name.isBlank() -> Text(stringResource(R.string.profile_initials_enter_name), color = ink)
            name == savedName.trim() && draftColor == savedColor ->
                Text(stringResource(R.string.profile_initials_match), style = MaterialTheme.typography.bodySmall, color = ink)
            else -> ProofRow(stringResource(R.string.profile_initials_draft), name, draftColor, ink, initials, avatar)
        }
        if (draftColor != savedColor) TextButton(onClick = { if (ready()) restoreSavedColor() }) {
            Text(stringResource(R.string.profile_initials_restore), color = ink)
        }
    }
}

@Composable
private fun ProofRow(label: String, name: String, color: String, ink: Color, initials: (String) -> String,
                     avatar: @Composable (String,String) -> Unit) {
    val known = ProfileAvatarPalette.selectedName(color)
    val tint = when {
        known != null -> known.replaceFirstChar { it.uppercase() }
        color.length == 7 && color.first() == '#' && color.drop(1).all { it in "0123456789abcdefABCDEF" } ->
            stringResource(R.string.profile_initials_custom_hex, color.uppercase(java.util.Locale.ROOT))
        else -> stringResource(R.string.profile_initials_custom_color)
    }
    val spoken = stringResource(R.string.profile_initials_description, label, initials(name), tint)
    Row(Modifier.fillMaxWidth().clearAndSetSemantics { contentDescription = spoken }, verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        avatar(name,color)
        Column(Modifier.weight(1f)) {
            Text(label, style = MaterialTheme.typography.labelMedium, color = ink)
            Text(tint, style = MaterialTheme.typography.bodySmall, color = ink)
        }
    }
}
