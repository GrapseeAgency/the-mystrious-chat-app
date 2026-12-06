package app.pulse.android.mirror

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.size
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.model.VerificationBadge
import app.pulse.domain.repository.PulseRepository
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive

/** Header state owns the account fence and stops polling when not visible. */
@Composable
internal fun currentProfileVerification(repository: PulseRepository, subject: String): VerificationBadge? {
    val epoch = repository.attachmentSessionKey()
    val account = remember(repository, epoch, subject) { repository.boundMembership() } ?: return null
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var badge by remember(account, epoch, subject) { mutableStateOf<VerificationBadge?>(null) }
    var visibleUntil by remember(account, epoch, subject) { mutableLongStateOf(0L) }
    LaunchedEffect(visibleUntil) {
        val deadline = visibleUntil
        if (deadline == 0L) return@LaunchedEffect
        delay((deadline - SystemClock.elapsedRealtime()).coerceAtLeast(0L))
        if (visibleUntil == deadline) { badge = null; visibleUntil = 0L }
    }
    LaunchedEffect(account, epoch, subject, lifecycle) {
        if (subject.isBlank() || epoch == null) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            try {
                while (repository.attachmentSessionKey() == epoch && account.attachmentSessionKey() == epoch) {
                    val started = SystemClock.elapsedRealtime()
                    val fresh = account.profileVerification(subject).getOrNull()
                    currentCoroutineContext().ensureActive()
                    if (repository.attachmentSessionKey() != epoch || account.attachmentSessionKey() != epoch ||
                        !lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) break
                    val deadline = started + 30_000L
                    badge = fresh?.takeIf { deadline > SystemClock.elapsedRealtime() }
                    visibleUntil = if (badge == null) 0L else deadline
                    delay((started + 20_000L - SystemClock.elapsedRealtime()).coerceAtLeast(1_000L))
                }
            } finally { badge = null; visibleUntil = 0L }
        }
    }
    return badge.takeIf { account.attachmentSessionKey() == epoch &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) && visibleUntil > SystemClock.elapsedRealtime() }
}

/** Community gets a gold rim; Premium a violet rim with a finite reflection. */
@Composable
internal fun ProfileVerificationRim(badge: VerificationBadge?, modifier: Modifier = Modifier) {
    var active by remember(badge) { mutableStateOf(badge != null && badge.validUntilEpochMs > System.currentTimeMillis()) }
    LaunchedEffect(badge) {
        if (badge == null) { active = false; return@LaunchedEffect }
        delay((badge.validUntilEpochMs - System.currentTimeMillis()).coerceAtLeast(0))
        active = false
    }
    val kind = badge?.kind
    if (!active || kind !in setOf("community", "premium")) return
    val reducing = app.pulse.ui.LocalPulseReducedMotion.current
    val sweep = remember(kind) { Animatable(0f) }
    LaunchedEffect(kind, reducing) {
        sweep.snapTo(0f)
        if (!reducing) sweep.animateTo(1f, tween(870))
    }
    val color = if (kind == "community") Color(0xFFEBC674) else Color(0xFFD1AEFF)
    Canvas(modifier) {
        val r = size.minDimension * 0.5f - 1.0.dp.toPx()
        if (r <= 0) return@Canvas
        drawCircle(color.copy(alpha = .71f), r, style = Stroke(1.1.dp.toPx()))
        if (!reducing && sweep.value > 0 && sweep.value < 1) {
            val energy = 1f - kotlin.math.abs(sweep.value * 2f - 1f)
            val rim = if (kind == "community") color else Color(0xFFF6EAFF)
            drawArc(rim.copy(alpha = energy * .91f), -90 + 360 * sweep.value, 25f, false,
                topLeft = center - Offset(r, r), size = Size(2 * r, 2 * r), style = Stroke(2.1.dp.toPx()))
        }
    }
}

/** A single glint for this viewed standard assertion; chat uses the plain mark. */
@Composable
internal fun ProfileVerifiedNameMark(badge: VerificationBadge?) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current
    val expiry = badge?.takeIf { it.kind == "standard" }?.validUntilEpochMs
    val enabled = !reduced && phase == Lifecycle.State.RESUMED && expiry != null
    var playedExpiry by remember { mutableStateOf<Long?>(null) }
    val light = remember(expiry, enabled) { Animatable(0f) }
    LaunchedEffect(expiry, enabled) {
        if (!enabled || expiry == null || playedExpiry == expiry) return@LaunchedEffect
        // Do not start decoration that would outlive the actual badge.
        if (expiry - System.currentTimeMillis() < 750L) return@LaunchedEffect
        playedExpiry = expiry
        light.animateTo(1f, tween(160))
        light.animateTo(0f, tween(480))
    }
    Box {
        MirrorVerifiedMark(badge)
        if (enabled && expiry != null) {
            Canvas(Modifier.align(Alignment.TopEnd).offset(x = 2.dp, y = (-2).dp).size(5.dp)) {
                val alpha = light.value * .8f
                if (alpha <= 0f || expiry <= System.currentTimeMillis()) return@Canvas
                val r = size.minDimension * .5f
                val k = r * .24f
                val x = size.width / 2
                val y = size.height / 2
                val glint = Path().apply {
                    moveTo(x, y - r)
                    lineTo(x + k, y - k)
                    lineTo(x + r, y)
                    lineTo(x + k, y + k)
                    lineTo(x, y + r)
                    lineTo(x - k, y + k)
                    lineTo(x - r, y)
                    lineTo(x - k, y - k)
                    close()
                }
                drawPath(glint, Color(0xFFB9DEFF), alpha = alpha)
            }
        }
    }
}
