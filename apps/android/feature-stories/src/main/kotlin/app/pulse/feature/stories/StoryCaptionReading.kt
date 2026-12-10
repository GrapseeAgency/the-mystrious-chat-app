package app.pulse.feature.stories

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp

internal data class StoryCaptionTarget(val story: String, val author: String, val owner: String,
                                      val video: Boolean, val asset: String, val expires: Long)

internal fun captionTarget(item: StoryViewerStateMachine.FlatStory?, owner: String?): StoryCaptionTarget? {
    val entry = item ?: return null
    val story = entry.story
    if (owner == null || story.caption.isBlank()) return null
    val video = story.isVideo || story.kind == "video"
    val path = (if (video) story.videoPath else if (requiresStoryPhoto(story)) story.imagePath else null)
        ?.takeIf { it.isNotBlank() } ?: return null
    return StoryCaptionTarget(story.id, entry.userId, owner, video, path, story.expiresAtEpochMs)
}

@Composable
internal fun StoryCaptionBadge(caption: String, onRead: () -> Unit, modifier: Modifier = Modifier) {
    Row(modifier.clip(RoundedCornerShape(14.dp)).background(Color(0xEA101722))
        .clickable(role = Role.Button, onClickLabel = "Read full caption", onClick = onRead)
        .defaultMinSize(minHeight = 48.dp).padding(horizontal = 14.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(caption, Modifier.weight(1f), color = Color.White, style = MaterialTheme.typography.bodyMedium,
            maxLines = 3, overflow = TextOverflow.Ellipsis)
        Text("Read", color = Color(0xFFFFF1CF), style = MaterialTheme.typography.labelLarge)
    }
}

/** Pure reading surface: no native share menu, playback action, fetch, or saved text. */
@Composable
internal fun StoryFullCaption(caption: String, onClose: () -> Unit) {
    BackHandler(onBack = onClose)
    Surface(modifier = Modifier.fillMaxSize().semantics { paneTitle = "Story caption" }, color = Color(0xFF101722)) {
        Column(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing).padding(horizontal = 20.dp)) {
            TextButton(onClick = onClose, modifier = Modifier.align(Alignment.End)) {
                Text("Close caption", color = Color(0xFFFFF1CF))
            }
            Column(Modifier.fillMaxWidth().weight(1f).verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Text("Story caption", Modifier.semantics { heading() }, color = Color.White,
                    style = MaterialTheme.typography.titleLarge)
                Text(caption, style = MaterialTheme.typography.bodyLarge, color = Color.White)
                Spacer(Modifier.height(16.dp))
            }
        }
    }
}
