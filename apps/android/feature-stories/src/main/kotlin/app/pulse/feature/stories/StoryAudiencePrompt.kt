package app.pulse.feature.stories

import androidx.compose.foundation.layout.Column
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import app.pulse.protocol.StoryAudienceReview
import kotlinx.coroutines.CancellationException

class StoryAudiencePromptState internal constructor() {
    var reviewed by mutableStateOf<StoryAudienceReview?>(null)
        internal set
    var legacy by mutableStateOf(false)
        internal set
    var legacyConfirmed by mutableStateOf(false)
        internal set
    var failed by mutableStateOf(false)
        internal set
    internal var revision by mutableIntStateOf(0)
    val canPost get() = reviewed != null || legacy && legacyConfirmed

    fun refresh() {
        reviewed = null
        legacy = false
        legacyConfirmed = false
        failed = false
        revision++
    }
}

@Composable
fun rememberStoryAudiencePrompt(owner: String?, load: suspend () -> Result<StoryAudienceReview?>): StoryAudiencePromptState {
    val state = remember(owner) { StoryAudiencePromptState() }
    LaunchedEffect(state, state.revision) {
        if (owner == null) {
            state.failed = true
            return@LaunchedEffect
        }
        try {
            val found = load().getOrThrow()
            state.reviewed = found
            state.legacy = found == null
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            state.failed = true
        }
    }
    return state
}

@Composable
fun StoryAudiencePrompt(state: StoryAudiencePromptState, enabled: Boolean) {
    Column {
        val reviewed = state.reviewed
        when {
            reviewed != null -> {
                Text("Audience: ${reviewed.label}", style = MaterialTheme.typography.titleSmall)
                Text("To change the default, go to Settings → Connections → Story audience & close friends.",
                    style = MaterialTheme.typography.bodySmall)
                TextButton(enabled = enabled, onClick = state::refresh) { Text("Refresh audience") }
            }
            state.failed -> {
                Text("Couldn’t verify the story audience. The draft is kept.", style = MaterialTheme.typography.bodySmall)
                TextButton(enabled = enabled, onClick = state::refresh) { Text("Retry audience") }
            }
            state.legacy -> {
                Text("This server does not provide an audience preview. Its existing story visibility setting still applies.",
                    style = MaterialTheme.typography.bodySmall)
                if (!state.legacyConfirmed) TextButton(enabled = enabled, onClick = { state.legacyConfirmed = true }) {
                    Text("Continue with the server’s audience")
                } else Text("Using the server’s audience", style = MaterialTheme.typography.titleSmall)
            }
            else -> Text("Checking the story audience…", style = MaterialTheme.typography.bodySmall)
        }
    }
}
