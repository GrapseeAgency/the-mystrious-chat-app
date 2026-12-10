package app.pulse.feature.settings

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.text.Normalizer
import java.util.Locale

/** Ephemeral presentation state, deliberately not saveable, logged, or passed to the repository. */
class LoadedBlockedNameFilter internal constructor() {
    var text by mutableStateOf("")
        private set
    var ticket by mutableStateOf(Any())
        private set
    var term by mutableStateOf("")
        private set
    private fun folded(value: String) = Normalizer.normalize(value, Normalizer.Form.NFC).lowercase(Locale.ROOT)
    fun acceptsName(displayed: String) = term.isEmpty() || folded(displayed).contains(term)
    fun forget() { ticket = Any(); text = ""; term = "" }
    internal fun edit(expected: Any, value: String): Boolean {
        if (ticket !== expected || text == value) return false
        text = value; term = folded(value.trim()); return true
    }
}

@Composable
fun rememberLoadedBlockedNameFilter(owner: Any?): LoadedBlockedNameFilter {
    val filter = remember(owner) { LoadedBlockedNameFilter() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(filter, lifecycle) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_PAUSE || event == Lifecycle.Event.ON_STOP) filter.forget()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); filter.forget() }
    }
    return filter
}

@Composable
fun LoadedBlockedFilterControls(filter: LoadedBlockedNameFilter, matches: Int, total: Int, more: Boolean,
                               editable: Boolean, owns: () -> Boolean, onEdit: () -> Unit) {
    val focus = LocalFocusManager.current
    val life = LocalLifecycleOwner.current.lifecycle
    val ticket = filter.ticket
    fun edit(text: String) {
        if (editable && owns() && life.currentState.isAtLeast(Lifecycle.State.RESUMED) && filter.edit(ticket, text)) onEdit()
    }
    Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)) {
        OutlinedTextField(value = filter.text, onValueChange = ::edit, enabled = editable,
            modifier = Modifier.fillMaxWidth(), singleLine = true,
            label = { Text(stringResource(R.string.blocked_filter_title)) },
            keyboardOptions = KeyboardOptions(autoCorrectEnabled = false, imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions(onDone = { focus.clearFocus() }))
        if (filter.text.isNotEmpty()) {
            TextButton(onClick = { edit("") }, enabled = editable) { Text(stringResource(R.string.blocked_filter_clear)) }
        }
        val summary = when {
            filter.term.isEmpty() -> stringResource(R.string.blocked_filter_local)
            matches == 0 -> stringResource(R.string.blocked_filter_none)
            else -> stringResource(R.string.blocked_filter_matches, matches, total)
        }
        Text(summary, style = MaterialTheme.typography.bodySmall)
        if (filter.term.isNotEmpty() && more) Text(stringResource(R.string.blocked_filter_more), style = MaterialTheme.typography.bodySmall)
    }
}
