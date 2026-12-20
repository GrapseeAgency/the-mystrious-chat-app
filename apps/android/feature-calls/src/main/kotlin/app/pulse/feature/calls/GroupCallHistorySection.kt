package app.pulse.feature.calls

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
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
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.GroupCallHistoryEntry
import app.pulse.domain.model.GroupCallHistoryPage
import app.pulse.domain.repository.PulseRepository
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle

/** Pages are ephemeral, and opening a chat requires a separate current-access check. */
@Composable
fun GroupCallHistorySection(
    repository: PulseRepository,
    onOpenRoom: (String) -> Unit,
    collapsedActionContentColor: Color = LocalContentColor.current,
) {
    val accountFlow = remember(repository) { repository.observeAccountRepository() }
    val initial = remember(repository) { repository.boundToCurrentAccount() }
    val account by accountFlow.collectAsStateWithLifecycle(initialValue = initial)
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) }
    var expanded by remember(account) { mutableStateOf(false) }
    if (active && expanded) {
        GroupCallHistoryPageView(account, onOpenRoom) { expanded = false }
    } else if (active) {
        // Native button chrome and interaction stay unchanged. Mirror supplies
        // the readable ink for its panel; a baseline caller can retain defaults.
        val colors = if (collapsedActionContentColor == Color.Unspecified) {
            ButtonDefaults.outlinedButtonColors()
        } else {
            ButtonDefaults.outlinedButtonColors(contentColor = collapsedActionContentColor)
        }
        OutlinedButton(onClick = { expanded = true }, modifier = Modifier.fillMaxWidth(), colors = colors) {
            Text("Group call history")
        }
    }
    DisposableEffect(lifecycle) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
}

@Composable
private fun GroupCallHistoryPageView(
    account: PulseRepository,
    onOpenRoom: (String) -> Unit,
    onCollapse: () -> Unit,
) {
    val bound = remember(account) { account.boundGroupCallHistory() }
    var path by remember(bound) { mutableStateOf(listOf<String?>(null)) }
    var page by remember(bound) { mutableStateOf<GroupCallHistoryPage?>(null) }
    var error by remember(bound) { mutableStateOf<String?>(null) }
    var retry by remember(bound) { mutableStateOf(0) }
    var requested by remember(bound) { mutableStateOf<GroupCallHistoryEntry?>(null) }
    val dateFormat = remember { DateTimeFormatter.ofLocalizedDateTime(FormatStyle.MEDIUM, FormatStyle.SHORT).withZone(ZoneId.systemDefault()) }

    LaunchedEffect(bound, path, retry) {
        page = null
        error = null
        requested = null
        if (bound == null) {
            error = "Group call history is unavailable."
        } else {
            bound.groupCallHistory(path.last()).fold(
                onSuccess = { if (bound.attachmentSessionKey() != null) page = it },
                onFailure = { error = "Could not load group call history." },
            )
        }
    }
    LaunchedEffect(bound, requested) {
        val row = requested ?: return@LaunchedEffect
        val directory = bound ?: return@LaunchedEffect
        val allowed = directory.confirmGroupCallHistoryRoom(row.roomId).isSuccess
        if (directory.attachmentSessionKey() == null) {
            page = null
            error = "Your signed-in account changed."
        } else if (allowed) {
            onOpenRoom(row.roomId)
        } else {
            page = null
            error = "This group could not be opened. Refresh to see your current history."
        }
        requested = null
    }

    Column(Modifier.fillMaxWidth().padding(vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        TextButton(onClick = onCollapse) { Text("Hide group call history") }
        val current = page?.takeIf { bound?.attachmentSessionKey() != null }
        if (error != null) {
            Text(error.orEmpty(), color = MaterialTheme.colorScheme.error)
            TextButton(onClick = { path = listOf(null); retry++ }) { Text("Retry") }
        } else if (current == null) {
            Text("Loading group calls…")
        } else if (current.items.isEmpty()) {
            Text(if (path.size == 1) "No group calls joined in the last 90 days." else "No more group calls.")
        } else {
            current.items.forEach { row ->
                TextButton(onClick = { requested = row }, enabled = requested == null, modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.fillMaxWidth()) {
                        Text(row.name, style = MaterialTheme.typography.titleSmall)
                        val mode = if (row.kind == CallKind.VIDEO) "Video" else "Voice"
                        Text("$mode · Joined · ${dateFormat.format(row.joinedAt)}", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
        }
        Row {
            if (path.size > 1) TextButton(onClick = {
                page = null; path = path.dropLast(1)
            }, enabled = requested == null) { Text("Newer") }
            current?.nextCursor?.let { next ->
                TextButton(onClick = { page = null; path = path + listOf(next) }, enabled = requested == null) {
                    Text("Older")
                }
            }
            if (current != null) TextButton(onClick = { page = null; path = listOf(null); retry++ },
                enabled = requested == null) { Text("Refresh") }
        }
    }
}
