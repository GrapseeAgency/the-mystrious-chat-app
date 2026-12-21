package app.pulse.feature.stories

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.protocol.StoryAudienceReview
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withTimeoutOrNull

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
    val request by rememberUpdatedState(load)
    LaunchedEffect(state, state.revision) {
        val started = state.revision
        if (owner == null) {
            state.failed = true
            return@LaunchedEffect
        }
        try {
            val outcome = withTimeoutOrNull(12_000) { request() }
            currentCoroutineContext().ensureActive()
            if (state.revision != started) return@LaunchedEffect
            if (outcome == null) {
                state.failed = true
                return@LaunchedEffect
            }
            val found = outcome.getOrThrow()
            state.reviewed = found
            state.legacy = found == null
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            if (state.revision == started) state.failed = true
        }
    }
    return state
}

private val AudiencePlate = Color(0xFF211A1D)
private val AudiencePrimary = Color(0xFFF8F0EA)
private val AudienceSecondary = Color(0xFFD8C6C0)
private val AudienceAccent = Color(0xFFFFC5A9)
private val AudienceDisabled = Color(0xFFA59691)

@Composable
private fun AudienceAction(label: String, enabled: Boolean, action: () -> Unit) {
    TextButton(
        onClick = action,
        enabled = enabled,
        modifier = Modifier.heightIn(min = 48.dp),
        colors = ButtonDefaults.textButtonColors(contentColor = AudienceAccent, disabledContentColor = AudienceDisabled),
    ) { Text(label) }
}

@Composable
fun StoryAudiencePrompt(state: StoryAudiencePromptState, enabled: Boolean) {
    // Both native composer routes place this panel on a dark editing canvas,
    // irrespective of the app-level Material color scheme.
    Surface(Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp),
        color = AudiencePlate, contentColor = AudiencePrimary) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 10.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)) {
            val reviewed = state.reviewed
            when {
                reviewed != null -> {
                    Text("Audience: ${reviewed.label}", color = AudiencePrimary,
                        style = MaterialTheme.typography.titleSmall, modifier = Modifier.semantics { heading() })
                    Text("To change the default, go to Settings → Connections → Story audience & close friends.",
                        color = AudienceSecondary, style = MaterialTheme.typography.bodySmall)
                    AudienceAction("Refresh audience", enabled) {
                        if (enabled && state.reviewed === reviewed) state.refresh()
                    }
                }
                state.failed -> {
                    Text("Couldn’t verify the story audience. The draft is kept.", color = AudiencePrimary,
                        style = MaterialTheme.typography.bodySmall, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                    AudienceAction("Retry audience", enabled) {
                        if (enabled && state.failed) state.refresh()
                    }
                }
                state.legacy -> {
                    Text("This server does not provide an audience preview. Its existing story visibility setting still applies.",
                        color = AudienceSecondary, style = MaterialTheme.typography.bodySmall)
                    if (!state.legacyConfirmed) AudienceAction("Continue with the server’s audience", enabled) {
                        if (enabled && state.legacy && !state.failed) state.legacyConfirmed = true
                    } else Text("Using the server’s audience", color = AudiencePrimary, style = MaterialTheme.typography.titleSmall)
                }
                else -> Text("Checking the story audience…", color = AudienceSecondary, style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
            }
        }
    }
}
