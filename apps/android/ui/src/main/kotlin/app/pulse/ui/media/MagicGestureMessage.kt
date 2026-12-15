package app.pulse.ui.media

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.layout.ContentScale
import app.pulse.ui.LocalPulseHighContrast
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.ui.composed
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.PulseMotionGate
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** UI-only Magic message; an inactive room never retains a revealed body. */
@Composable
fun MagicGestureMessage(id: String, content: String, color: Color) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var revealed by remember(id, content, lifecycle) { mutableStateOf(false) }
    var openingRequest by remember(id, content, lifecycle) { mutableStateOf<Any?>(null) }
    val opening = openingRequest != null
    val aperture = remember(id, content, lifecycle) { Animatable(0f) }
    val reduced = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val gestures by MagicGestureDeviceSettings.observe()
    var travel by remember(id, content, lifecycle, gestures.swipe, gestures.sensitivity) { mutableFloatStateOf(0f) }
    var openingFrom by remember(id, content, lifecycle) { mutableFloatStateOf(0f) }
    val trackingAperture = if (reduced) 0f else travel * if (gentle) .18f else .66f
    val shownAperture = if (opening) maxOf(aperture.value, openingFrom) else trackingAperture
    DisposableEffect(lifecycle, id, content) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) { revealed = false; openingRequest = null; travel = 0f; openingFrom = 0f }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            revealed = false
            openingRequest = null
        }
    }
    LaunchedEffect(id, content, lifecycle, openingRequest, active, reduced, gentle) {
        val request = openingRequest
        if (request == null || !active) {
            aperture.snapTo(0f)
            return@LaunchedEffect
        }
        if (!reduced) {
            aperture.snapTo(openingFrom)
            aperture.animateTo(1f, tween(if (gentle) 160 else 235, easing = CubicBezierEasing(.2f, .72f, .22f, 1f)))
        }
        if (openingRequest === request && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            revealed = true
            openingRequest = null
        }
    }
    val reveal: () -> Unit = {
        if (openingRequest == null && !revealed && lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
            openingFrom = if (reduced) 0f else travel * if (gentle) .18f else .66f
            if (reduced) revealed = true else openingRequest = Any()
        }
    }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (!active || !revealed) {
            Row(Modifier.fillMaxWidth().heightIn(min = 52.dp)
                .background(color.copy(alpha = .045f), RoundedCornerShape(12.dp))
                .border(1.dp, color.copy(alpha = .25f), RoundedCornerShape(12.dp))
                .clickable(enabled = active && !opening, role = Role.Button, onClickLabel = "Reveal message", onClick = reveal)
                .semantics { stateDescription = if (opening) "Opening" else if (travel >= 1f) "Release to reveal" else "Covered" }
                .magicRevealSwipe(id, content, active && !opening && gestures.swipe, gestures.sensitivity, reveal,
                    progress = { travel = it })
                .padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(42.dp), contentAlignment = Alignment.Center) {
                    if (shownAperture > 0f) {
                        CinderReflection(shownAperture, Modifier.matchParentSize(), turn = 64f * shownAperture)
                    }
                    MagicAperture(color, shownAperture, Modifier.size(37.dp))
                }
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    MagicFrostInk(shownAperture)
                    Text("MAGIC REVEAL", color = color, fontSize = 11.sp, letterSpacing = 1.5.sp,
                        fontWeight = FontWeight.SemiBold)
                    Text(if (opening) "Opening…" else if (travel >= 1f) "Release to reveal" else if (gestures.swipe) "Swipe across or tap to read" else "Tap to read",
                        color = color.copy(alpha = .9f), fontSize = 12.sp)
                }
            }
            if (!opening && active) key(id, content, lifecycle) {
                if (gestures.shake) AnuxeveShakeReveal(id, content, color, gestures.sensitivity, reveal)
                if (gestures.blow) AnuxeveBlowReveal(id, content, color, reveal)
            }
        } else {
            androidx.compose.foundation.text.selection.SelectionContainer {
                Text(content, color = color, fontSize = 15.sp, lineHeight = 22.sp)
            }
            Text("Cover again", color = color, fontSize = 12.sp, modifier = Modifier.heightIn(min = 48.dp)
                .clickable(role = Role.Button) { revealed = false }.padding(vertical = 12.dp))
        }
    }
}

/** Identical optical plate for every language, author, and note length. A
 * text-blur filter would still put the private body into the render tree. */
@Composable
private fun MagicFrostInk(progress: Float) {
    if (LocalPulseHighContrast.current) return
    Image(
        painterResource(app.pulse.ui.R.drawable.magic_frost_ink),
        contentDescription = null,
        modifier = Modifier.widthIn(max = 148.dp).fillMaxWidth().aspectRatio(660f / 108f)
            .alpha(1f - .45f * progress.coerceIn(0f, 1f)),
        contentScale = ContentScale.Fit,
        alignment = Alignment.CenterStart,
    )
}

/** Original vector iris. The covered composition never receives the message body. */
@Composable
private fun MagicAperture(ink: Color, progress: Float, modifier: Modifier) {
    Canvas(modifier) {
        val radius = size.minDimension * .44f
        val center = Offset(size.width / 2f, size.height / 2f)
        fun point(angle: Float, ring: Float) = center + Offset(cos(angle) * radius * ring, sin(angle) * radius * ring)
        val gold = Color(0xFFC99662)
        drawCircle(ink.copy(alpha = .07f), radius * 1.1f, center)
        drawCircle(ink.copy(alpha = .38f), radius, center, style = Stroke(1.dp.toPx()))
        repeat(6) { blade ->
            val angle = (blade * Math.PI / 3f).toFloat() + .54f * progress
            drawPath(Path().apply {
                val a = point(angle - .45f, .91f)
                val b = point(angle + .48f, .91f)
                val c = point(angle + .74f, .28f + .51f * progress)
                moveTo(a.x, a.y)
                lineTo(b.x, b.y)
                lineTo(c.x, c.y)
                close()
            }, if (blade % 2 == 0) gold.copy(alpha = .78f) else ink.copy(alpha = .51f))
        }
        drawCircle(gold.copy(alpha = .46f * progress), radius * (.18f + .38f * progress), center,
            style = Stroke(1.dp.toPx()))
    }
}

private fun Modifier.magicRevealSwipe(
    id: String,
    content: String,
    enabled: Boolean,
    sensitivity: MagicGestureSensitivity,
    onReveal: () -> Unit,
    progress: (Float) -> Unit = {},
): Modifier = composed {
    val commit by rememberUpdatedState(onReveal)
    val preview by rememberUpdatedState(progress)
    if (!enabled) this else pointerInput(id, content, sensitivity) {
        val threshold = sensitivity.swipeDp.dp.toPx()
        try {
            awaitEachGesture {
                val first = awaitFirstDown(requireUnconsumed = false)
                var horizontal = false
                try {
                    while (true) {
                        val change = awaitPointerEvent().changes.singleOrNull()?.takeIf { it.id == first.id } ?: break
                        if (change.isConsumed) break
                        val delta = change.position - first.position
                        val dx = abs(delta.x); val dy = abs(delta.y)
                        if (!horizontal) {
                            if (!change.pressed || (dy >= viewConfiguration.touchSlop && dy >= dx)) break
                            if (dx < viewConfiguration.touchSlop || dx <= 1.25f * dy) continue
                            horizontal = true
                        }
                        val amount = if (dx > 1.25f * dy) (dx / threshold).coerceIn(0f, 1f) else 0f
                        preview(amount)
                        change.consume()
                        if (!change.pressed) {
                            if (amount >= 1f) commit()
                            break
                        }
                    }
                } finally { preview(0f) }
            }
        } finally { preview(0f) }
    }
}

private enum class PracticeGesture(val label: String) {
    TAP("Tap"), SWIPE("Swipe"), SHAKE("Shake"), BLOW("Blow");

    fun enabled(options: MagicGestureDeviceOptions): Boolean = when (this) {
        TAP -> true
        SWIPE -> options.swipe
        SHAKE -> options.shake
        BLOW -> options.blow
    }
}

/** Local practice uses the production cover art and recognizer, never the sensor controls. */
@Composable
fun MagicGestureSwipePractice(modifier: Modifier = Modifier) {
    val options by MagicGestureDeviceSettings.observe()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val active = phase == Lifecycle.State.RESUMED
    val reduced = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    var method by remember { mutableStateOf(PracticeGesture.TAP) }
    val current = method.takeIf { it.enabled(options) } ?: PracticeGesture.TAP
    var opening by remember(lifecycle, active, current, options) { mutableStateOf(false) }
    var revealed by remember(lifecycle, active, current, options) { mutableStateOf(false) }
    val aperture = remember(lifecycle, active, current, options) { Animatable(0f) }
    val ink = androidx.compose.material3.MaterialTheme.colorScheme.onSurface
    val accent = androidx.compose.material3.MaterialTheme.colorScheme.primary
    val shape = RoundedCornerShape(12.dp)
    LaunchedEffect(current, options) {
        if (!method.enabled(options)) method = PracticeGesture.TAP
    }
    LaunchedEffect(opening, revealed, reduced, gentle, active, aperture) {
        if (!opening || !active) {
            if (!revealed) aperture.snapTo(0f)
            return@LaunchedEffect
        }
        if (reduced) aperture.snapTo(1f)
        else aperture.animateTo(1f, tween(if (gentle) 220 else 380, easing = CubicBezierEasing(.2f, .72f, .22f, 1f)))
        if (lifecycle.currentState == Lifecycle.State.RESUMED) revealed = true
        opening = false
    }
    val practice: () -> Unit = {
        if (lifecycle.currentState == Lifecycle.State.RESUMED && !opening) {
            if (revealed) revealed = false else opening = true
        }
    }
    val action = when {
        revealed -> "Reset practice"
        current == PracticeGesture.SHAKE -> "Simulate shake"
        current == PracticeGesture.BLOW -> "Simulate blow"
        else -> "Reveal practice"
    }
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text("Practice Magic Gesture", fontWeight = FontWeight.SemiBold, color = ink)
        Text("Device only. Shake and blow are simulated here; no motion sensor or microphone is used.", fontSize = 12.sp, color = ink)
        Column(Modifier.selectableGroup(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            PracticeGesture.entries.chunked(2).forEach { methods ->
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    methods.forEach { candidate ->
                        val selected = current == candidate
                        val enabled = active && candidate.enabled(options)
                        Box(
                            Modifier.weight(1f).heightIn(min = 48.dp)
                                .background(accent.copy(alpha = if (selected) .14f else .04f), shape)
                                .border(1.dp, accent.copy(alpha = if (selected) .75f else .22f), shape)
                                .selectable(selected, enabled = enabled, role = Role.RadioButton) { method = candidate }
                                .padding(horizontal = 8.dp, vertical = 6.dp),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text(if (candidate.enabled(options)) candidate.label else "${candidate.label} · Off",
                                fontSize = 12.sp, color = ink.copy(alpha = if (enabled) 1f else .66f))
                        }
                    }
                }
            }
        }
        Row(
            Modifier.fillMaxWidth().heightIn(min = 60.dp)
                .background(accent.copy(alpha = .07f), shape)
                .border(1.dp, accent.copy(alpha = .36f), shape)
                .clickable(enabled = active && !opening, role = Role.Button, onClickLabel = action, onClick = practice)
                .magicRevealSwipe("practice", "", active && !revealed && !opening && current == PracticeGesture.SWIPE,
                    options.sensitivity, practice)
                .padding(10.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            MagicAperture(accent, if (revealed) 1f else aperture.value, Modifier.size(35.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                if (!revealed) MagicFrostInk(aperture.value)
                Text(
                    when {
                        revealed -> "Revealed · Tap to reset"
                        opening -> "Opening…"
                        current == PracticeGesture.SWIPE -> "Swipe at your chosen strength, or tap to reveal"
                        current == PracticeGesture.TAP -> "Tap to reveal"
                        else -> action
                    },
                    color = ink,
                    fontSize = 13.sp,
                )
            }
        }
    }
}
