package app.pulse.android.mirror

import androidx.compose.foundation.layout.Column
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import app.pulse.domain.model.Message
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.launch

/** A report never needs the hidden account id. Review is invalidated on account, body or mask change. */
@Composable
internal fun MaskReportControl(repository: PulseRepository, viewer: String, message: Message, mask: String, color: Color) {
    val epoch = repository.attachmentSessionKey() ?: return
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val scope = rememberCoroutineScope()
    key(viewer, epoch, message.conversationId, message.id, mask, message.body) {
        val bound = remember(repository) { repository.boundToCurrentAccount() }
        var show by remember { mutableStateOf(false) }
        var busy by remember { mutableStateOf(false) }
        var accepted by remember { mutableStateOf(false) }
        var failed by remember { mutableStateOf(false) }
        fun current() = repository.viewerId == viewer && repository.attachmentSessionKey() == epoch &&
            bound.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
            (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } != false)
        TextButton(onClick = { if (current()) show = true }, enabled = !busy && !accepted) {
            Text(when {
                accepted -> "Reported"
                busy -> "Reporting…"
                failed -> "Not confirmed · Retry"
                else -> "Report masked message"
            }, fontSize = 12.sp, color = color)
        }
        if (show) AlertDialog(
            onDismissRequest = { show = false },
            title = { Text("Report this masked message?") },
            text = {
                Column {
                    Text("Choosing a reason shares this message privately with moderation. It won’t reveal the sender to you.")
                    listOf("harassment", "spam", "unsafe", "other").forEach { reason ->
                        TextButton(onClick = {
                            show = false
                            if (!current() || busy) return@TextButton
                            busy = true
                            scope.launch {
                                try {
                                    if (!current()) return@launch
                                    val result = bound.reportMaskedMessage(message.conversationId, message.id, mask, message.body, reason)
                                    if (current()) { accepted = result.isSuccess; failed = result.isFailure }
                                } finally { busy = false }
                            }
                        }) { Text(reason.replaceFirstChar { it.uppercase() }) }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { show = false }) { Text("Cancel") } },
        )
    }
}
