package app.pulse.android.mirror

import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import app.pulse.domain.model.VerificationBadge
import kotlinx.coroutines.delay

/** Use only unexpired server assertions. Never derive a badge from identity text or role. */
@Composable
internal fun MirrorVerifiedMark(badge: VerificationBadge?, modifier: Modifier = Modifier) {
    if (badge == null) return
    var expired by remember(badge) { mutableStateOf(badge.validUntilEpochMs <= System.currentTimeMillis()) }
    LaunchedEffect(badge) {
        delay((badge.validUntilEpochMs - System.currentTimeMillis()).coerceAtLeast(0L))
        expired = true
    }
    if (expired) return
    when (badge.kind) {
        "premium" -> MirrorLucideIcon("LGem", Color(0xFFC5A3FF), modifier.size(13.dp), description = "Premium verified")
        "community" -> MirrorLucideIcon("LStar", Color(0xFFFBC02D), modifier.size(13.dp), description = "Community verified")
        "standard" -> MirrorLucideIcon("LBadgeCheck", Color(0xFF62A8FF), modifier.size(13.dp), description = "Identity verified")
    }
}
