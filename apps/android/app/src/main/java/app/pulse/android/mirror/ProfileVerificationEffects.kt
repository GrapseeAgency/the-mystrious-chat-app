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

/** Community keeps its warm unbroken rim. Premium facets reflect the light at each cut. */
@Composable
internal fun ProfileVerificationRim(badge: VerificationBadge?, modifier: Modifier = Modifier) {
    if (badge == null || badge.kind !in setOf("community", "premium")) return
    var active by remember(badge) { mutableStateOf(badge.validUntilEpochMs > System.currentTimeMillis()) }
    LaunchedEffect(badge) {
        delay((badge.validUntilEpochMs - System.currentTimeMillis()).coerceAtLeast(0L))
        active = false
    }
    val phase by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
    if (!active || badge.validUntilEpochMs <= System.currentTimeMillis() || !phase.isAtLeast(Lifecycle.State.RESUMED)) return
    val still = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
    val gentle = app.pulse.ui.LocalPulseGentleMotion.current
    val premium = badge.kind == "premium"
    val sweep = remember(badge.kind) { Animatable(0f) }
    var presented by remember(badge.kind) { mutableStateOf(false) }
    LaunchedEffect(badge.kind, still, gentle) {
        sweep.snapTo(0f)
        if (!still && !presented && badge.validUntilEpochMs - System.currentTimeMillis() >= 1_000L) {
            presented = true
            sweep.animateTo(1f, tween(if (gentle) 650 else 890))
        }
    }
    val tint = if (premium) Color(0xFFD1AEFF) else Color(0xFFEBC674)
    Canvas(modifier) {
        if (badge.validUntilEpochMs <= System.currentTimeMillis()) return@Canvas
        val r = size.minDimension * .5f - 1.1.dp.toPx()
        if (r <= 0f) return@Canvas
        val t = if (still) 0f else sweep.value
        val current = -90f + 360f * t
        val intensity = (1f - kotlin.math.abs(2f * t - 1f)) * if (gentle) .62f else 1f
        drawCircle(tint.copy(alpha = if (premium) .56f else .71f), r, style = Stroke(1.05.dp.toPx()))
        if (!premium) {
            if (intensity > 0f) {
                drawArc(tint.copy(alpha = .80f * intensity), current, 28f, false,
                    topLeft = center - Offset(r, r), size = Size(2 * r, 2 * r), style = Stroke(2.dp.toPx()))
            }
            return@Canvas
        }
        if (r < 9.dp.toPx()) return@Canvas
        val seat = r - 1.6.dp.toPx()
        for (index in 0 until 12) {
            val angle = -90f + index * 30f
            val radians = angle * kotlin.math.PI / 180.0
            val outward = Offset(kotlin.math.cos(radians).toFloat(), kotlin.math.sin(radians).toFloat())
            val tangent = Offset(-outward.y, outward.x)
            val middle = center + outward * seat
            val tall = (if (index % 3 == 0) 2f else 1.3f).dp.toPx()
            val wide = (if (index % 3 == 0) 2.55f else 1.75f).dp.toPx()
            val tip = middle + outward * tall
            val left = middle - tangent * wide
            val right = middle + tangent * wide
            val base = middle - outward * tall
            val distance = kotlin.math.abs((((current - angle + 540f) % 360f) - 180f))
            val reflection = (1f - distance / 44f).coerceIn(0f, 1f) * intensity
            val face = Path().apply {
                moveTo(tip.x, tip.y); lineTo(right.x, right.y)
                lineTo(base.x, base.y); lineTo(left.x, left.y); close()
            }
            drawPath(face, tint, alpha = .58f, style = Stroke(.7.dp.toPx()))
            if (reflection > 0f) {
                val upperCut = Path().apply {
                    moveTo(tip.x, tip.y); lineTo(left.x, left.y); lineTo(right.x, right.y); close()
                }
                drawPath(upperCut, Color(0xFFF8EFFF), alpha = .92f * reflection)
                drawLine(Color(0xFFAE81F0), left, right, strokeWidth = .7.dp.toPx(), alpha = .78f * reflection)
            }
        }
    }
}

/** A single glint for this viewed standard assertion; chat uses the plain mark. */
@Composable
internal fun ProfileVerifiedNameMark(badge: VerificationBadge?) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val reduced = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.PulseMotionGate.quiet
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
