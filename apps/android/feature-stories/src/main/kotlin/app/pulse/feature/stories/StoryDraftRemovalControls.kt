package app.pulse.feature.stories

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate

/** Shared local-only review UI; the mounted composer owns the exact media identity and decision. */
@Composable
fun StoryDraftRemovalControls(photo: Boolean, reviewing: Boolean, onReview: () -> Unit,
                                      onKeep: () -> Unit, onRemove: () -> Unit) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(7.dp)) {
            StoryProofSleeve(reviewing)
            if (reviewing) {
                Text(stringResource(if (photo) R.string.story_remove_photo_question else R.string.story_remove_video_question),
                    style = MaterialTheme.typography.titleSmall, color = Color.White,
                    modifier = Modifier.semantics { heading(); liveRegion = LiveRegionMode.Polite })
            } else {
                TextButton(onClick = onReview, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(stringResource(if (photo) R.string.story_review_photo_removal else R.string.story_review_video_removal),
                        color = Color.White)
                }
            }
        }
        if (reviewing) {
            Text(stringResource(R.string.story_remove_media_detail), color = Color.White,
                style = MaterialTheme.typography.bodySmall)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedButton(onClick = onKeep, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) {
                    Text(stringResource(if (photo) R.string.story_keep_photo else R.string.story_keep_video), color = Color.White)
                }
                TextButton(onClick = onRemove, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) {
                    Text(stringResource(if (photo) R.string.story_remove_photo else R.string.story_remove_video), color = Color.White)
                }
            }
        }
    }
}

/** The slip lifts out of its sleeve only to indicate a question, never a removal receipt. */
@Composable
private fun StoryProofSleeve(reviewing: Boolean) {
    val still = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val lift by animateFloatAsState(if (reviewing) 3f else 0f,
        animationSpec = if (still) snap() else tween(if (gentle) 200 else 145), label = "Draft sleeve")
    Canvas(Modifier.size(24.dp)) {
        val u = size.minDimension / 24f
        val slip = Path().apply {
            moveTo(5*u, (13-lift)*u); lineTo(5*u, (6-lift)*u)
            lineTo(17*u, (6-lift)*u); lineTo(17*u, (12-lift)*u)
            moveTo(8*u, (9-lift)*u); lineTo(12*u, (9-lift)*u)
        }
        val sleeve = Path().apply {
            moveTo(3*u, 11*u); lineTo(9*u, 15*u); lineTo(13*u, 15*u); lineTo(20*u, 11*u)
            lineTo(20*u, 20*u); lineTo(3*u, 20*u); close()
        }
        val stroke = Stroke(1.45f*u, cap = StrokeCap.Round, join = StrokeJoin.Round)
        drawPath(slip, Color.White.copy(alpha = .83f), style = stroke)
        drawPath(sleeve, Color.White, style = stroke)
    }
}
