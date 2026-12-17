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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.PointerEventPass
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
fun MagicGestureMessage(id: String, content: String, color: Color, expiresAtMs: Long? = null,
                        preciseThread: Boolean = false, touchOnly: Boolean = false,
                         recipientReaderAllowed: (() -> Boolean)? = null) {
    if (recipientReaderAllowed == null) {
        MagicGestureSurface(id, content, color, expiresAtMs, preciseThread, touchOnly, null)
        return
    }
    val reader by rememberUpdatedState(recipientReaderAllowed)
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val window = LocalWindowInfo.current
    val shown = window.isWindowFocused && phase.isAtLeast(Lifecycle.State.RESUMED) && reader?.invoke() == true
    val visit = remember(id, content, expiresAtMs, lifecycle, window, shown) {
        java.util.concurrent.atomic.AtomicBoolean(shown)
    }
    DisposableEffect(visit) { onDispose { visit.set(false) } }
    if (!shown) {
        // Do not mount either clear text or sensor controls under a cover.
        Text(if (expiresAtMs?.let { it <= System.currentTimeMillis() } == true)
            "Magic message expired" else "Magic message covered", color = color)
        return
    }
    key(visit) {
        MagicGestureSurface(id, content, color, expiresAtMs, preciseThread, touchOnly) {
            visit.get() && reader?.invoke() == true && window.isWindowFocused &&
                lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
        }
    }
}

@Composable
private fun MagicGestureSurface(id: String, content: String, color: Color, expiresAtMs: Long?,
                                preciseThread: Boolean, touchOnly: Boolean, liveReader: (() -> Boolean)?) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    var expired by remember(id, expiresAtMs) { mutableStateOf(false) }
    fun stillLive() = expiresAtMs?.let { System.currentTimeMillis() < it } ?: true
    fun readerCurrent() = liveReader?.invoke() != false
    fun canUse() = readerCurrent() && window.isWindowFocused && stillLive() &&
        lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
    var active by remember(lifecycle) { mutableStateOf(lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) }
    var revealed by remember(id, content, lifecycle) { mutableStateOf(false) }
    var openingRequest by remember(id, content, lifecycle) { mutableStateOf<Any?>(null) }
    val opening = openingRequest != null
    var tapQuietUntil by remember(id, content, lifecycle) { mutableStateOf(0L) }
    val aperture = remember(id, content, lifecycle) { Animatable(0f) }
    val reduced = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val gestures by MagicGestureDeviceSettings.observe()
    var travel by remember(id, content, lifecycle, gestures.swipe, gestures.sensitivity) { mutableFloatStateOf(0f) }
    var openingFrom by remember(id, content, lifecycle) { mutableFloatStateOf(0f) }
    var touch by remember(id, content, lifecycle) { mutableStateOf<MagicVeilContact?>(null) }
    var returning by remember(id, content, lifecycle) { mutableStateOf<Any?>(null) }
    val touchFade = remember(id, content, lifecycle) { Animatable(1f) }
    fun dropMark() { touch = null; returning = null }
    fun handleTouch(next: MagicVeilContact?) {
        if (next != null) {
            if (!reduced && active && focused && readerCurrent()) { touch = next; returning = null }
        } else if (touch != null && returning == null) returning = Any()
    }
    LaunchedEffect(returning, reduced, active, focused) {
        val settling = returning
        touchFade.snapTo(1f)
        if (reduced || !active || !focused) { dropMark(); return@LaunchedEffect }
        if (settling == null) return@LaunchedEffect
        touchFade.animateTo(0f, tween(if (gentle) 140 else 265,
            easing = CubicBezierEasing(.16f, .72f, .29f, 1f)))
        if (returning === settling) dropMark()
    }
    var shake by remember(id, content, gestures.shake, gestures.sensitivity) { mutableStateOf<Float?>(null) }
    var breath by remember(id, content, gestures.blow) { mutableStateOf<Float?>(null) }
    fun readAperture() = if (reduced) 0f else maxOf(travel, shake ?: 0f, breath ?: 0f) * if (gentle) .18f else .72f
    val shownAperture = if (opening) maxOf(aperture.value, openingFrom) else readAperture()
    val listeningLabel = when {
        shake != null -> if ((shake ?: 0f) >= .5f) "A shake registered. Move back to open." else "Listening for a shake."
        breath != null -> "Listening for a short breath."
        else -> null
    }
    LaunchedEffect(id, expiresAtMs) {
        val deadline = expiresAtMs ?: return@LaunchedEffect
        while (true) {
            val left = deadline - System.currentTimeMillis()
            if (left <= 0) {
                expired = true; revealed = false; openingRequest = null; dropMark()
                break
            }
            kotlinx.coroutines.delay(left.coerceAtMost(60_000L))
        }
    }
    LaunchedEffect(focused) {
        if (!focused) { revealed = false; openingRequest = null; travel = 0f; shake = null; breath = null; dropMark() }
    }
    DisposableEffect(lifecycle, id, content) {
        val observer = LifecycleEventObserver { _, _ ->
            active = lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)
            if (!active) { revealed = false; openingRequest = null; travel = 0f; openingFrom = 0f; shake = null; breath = null; dropMark() }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            revealed = false
            openingRequest = null
        }
    }
    LaunchedEffect(id, content, lifecycle, openingRequest, active, focused, expired, reduced, gentle) {
        val request = openingRequest
        if (request == null || !active || !focused || expired) {
            aperture.snapTo(0f)
            return@LaunchedEffect
        }
        if (!reduced) {
            aperture.snapTo(openingFrom)
            aperture.animateTo(1f, tween(if (gentle) 160 else 235, easing = CubicBezierEasing(.2f, .72f, .22f, 1f)))
        }
        if (openingRequest === request && canUse()) {
            revealed = true
            openingRequest = null
        }
    }
    val reveal: () -> Unit = {
        if (openingRequest == null && !revealed && canUse()) {
            openingFrom = readAperture()
            if (reduced) revealed = true else openingRequest = Any()
        }
    }
    if (expired || !stillLive()) { Text("Magic message expired", color = color); return }
    if (!readerCurrent()) { Text("Magic message covered", color = color); return }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (!active || !focused || !revealed) {
            val shape = RoundedCornerShape(12.dp)
            Box(Modifier.fillMaxWidth().heightIn(min = 64.dp)
                .background(color.copy(alpha = .044f), shape)
                .border(1.dp, color.copy(alpha = .28f), shape)
                .threadMagicTapFence(id, content, preciseThread && active && focused && !opening) { tapQuietUntil = it }
                .clickable(enabled = active && focused && !opening, role = Role.Button, onClickLabel = "Reveal message") {
                    if (!preciseThread || android.os.SystemClock.uptimeMillis() >= tapQuietUntil) reveal()
                }
                .semantics { stateDescription = if (opening) "Opening" else if (travel >= 1f) "Release to reveal" else "Covered" }
                .magicRevealSwipe(id, content, active && focused && !opening && gestures.swipe, gestures.sensitivity, reveal,
                    progress = { if (readerCurrent()) travel = it }, contact = { handleTouch(it) }, preciseThread = preciseThread)) {
                MagicVellum(color, touch, touchFade.value, shownAperture, Modifier.matchParentSize())
                Column(Modifier.padding(horizontal = 14.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    Text("Magic Gesture", color = color, fontSize = 13.sp, fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.background(color.copy(alpha = .035f), shape))
                    Text(if (opening) "Opening…" else if (travel >= 1f) "Release to reveal"
                        else listeningLabel ?: if (gestures.swipe) "Swipe across or tap to read" else "Tap to read",
                        color = color.copy(alpha = .92f), fontSize = 12.sp)
                }
            }
            if (!opening && !touchOnly) key(id, content, lifecycle) {
                val sensorGate = if (liveReader == null) null else ::canUse
                if (gestures.shake) AnuxeveShakeReveal(id, content, color, gestures.sensitivity, reveal,
                    reportProgress = { if (readerCurrent()) shake = it }, readerAllowsInput = sensorGate)
                if (gestures.blow) AnuxeveBlowReveal(id, content, color, reveal,
                    reportProgress = { if (readerCurrent()) breath = it }, readerAllowsInput = sensorGate)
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

/** A live coordinate in the authored iris. The covered composition never receives the message body. */
@Composable
private fun MagicAperture(ink: Color, progress: Float, modifier: Modifier) {
    val stronger = LocalPulseHighContrast.current
    PressroomMaterial(PressroomCells.iris(progress), modifier, enabled = !stronger) {
        MagicApertureVector(ink, progress, modifier, stronger)
    }
}

@Composable
private fun MagicApertureVector(ink: Color, progress: Float, modifier: Modifier, stronger: Boolean) {
    Canvas(modifier) {
        val radius = size.minDimension * .44f
        val center = Offset(size.width / 2f, size.height / 2f)
        fun point(angle: Float, ring: Float) = center + Offset(cos(angle) * radius * ring, sin(angle) * radius * ring)
        if (radius <= 0f) return@Canvas
        val gate = progress.coerceIn(0f,1f)
        val edge = if (stronger) ink else Color(0xFFDEBD91)
        val mist = if (stronger) ink else Color(0xFF709CAD)
        val pore = .16f + gate * .54f
        drawCircle(Brush.radialGradient(listOf(mist.copy(alpha = .34f * gate), ink.copy(alpha = .045f), Color.Transparent),
            center = center, radius = radius * 1.10f), radius * 1.10f, center)
        drawCircle(edge.copy(alpha = .65f), radius, center, style = Stroke(.85.dp.toPx()))
        drawCircle(ink.copy(alpha = .31f), radius * .90f, center, style = Stroke(.55.dp.toPx()))
        for (i in 0 until 24) {
            val angle = (i * Math.PI / 12f).toFloat()
            drawLine(edge.copy(alpha = if (i % 6 == 0) .73f else .31f),
                point(angle,.93f), point(angle,.99f), if(i % 6 == 0) 1.dp.toPx() else .55.dp.toPx())
        }
        repeat(7) { blade ->
            val angle = (blade * 2 * Math.PI / 7).toFloat() + .62f * gate
            val a = point(angle - .42f, .86f)
            val b = point(angle + .43f, .84f)
            val c = point(angle + .51f, pore)
            val u = point(angle + .86f, .61f)
            val v = point(angle + .55f, .42f + .23f * gate)
            val foil = Path().apply {
                moveTo(a.x, a.y); lineTo(b.x, b.y); cubicTo(u.x,u.y,v.x,v.y,c.x,c.y)
                lineTo(a.x, a.y); close()
            }
            drawPath(foil, Brush.linearGradient(listOf(edge.copy(alpha = .88f), mist.copy(alpha = .59f), ink.copy(alpha = .19f)), a, c))
            drawPath(foil, edge.copy(alpha = .33f), style = Stroke(.55.dp.toPx()))
        }
        drawCircle(mist.copy(alpha = .37f + .42f * gate), radius * pore, center, style = Stroke(.80.dp.toPx()))
    }
}

/** A contact is measured location and pace, never inferred force or saved gesture history. */
private data class MagicVeilContact(val x: Float, val y: Float, val pace: Float, val direction: Float)

@Composable
private fun MagicVellum(
    ink: Color, contact: MagicVeilContact?, remaining: Float, aperture: Float, modifier: Modifier,
) {
    val stronger = LocalPulseHighContrast.current
    Canvas(modifier) {
        if (size.width <= 0 || size.height <= 0) return@Canvas
        val amount = aperture.coerceIn(0f, 1f)
        val level = if (contact == null) amount else maxOf(remaining * .76f, amount)
        val finger = Offset(size.width * (contact?.x ?: .71f), size.height * (contact?.y ?: .51f))
        val marked = if (stronger) .21f else .43f
        val radius = size.height * (.23f + .34f * amount + .14f * (contact?.pace ?: 0f)) + 1.dp.toPx()
        // Readable controls remain above a quiet, unprinted surface. Fibres never use the body.
        if (!stronger) {
            for (line in 0 until 30) {
                val fx = .035f + ((line * 23 + 17) % 91) / 100f
                val fy = .095f + ((line * 37 + 9) % 79) / 100f
                val point = Offset(size.width * fx, size.height * fy)
                val distance = (point - finger).getDistance()
                val strain = (1f - distance / (radius * 1.6f)).coerceIn(0f, 1f) * level
                val bend = size.height * (if (point.y < finger.y) -.11f else .11f) * strain
                val reach = size.width * (.045f + .055f * ((line * 3) % 7) / 7f)
                val end = Offset((point.x + reach).coerceAtMost(size.width * .96f), point.y)
                if (end.x <= point.x) continue
                val fibre = Path().apply {
                    moveTo(point.x, point.y)
                    quadraticBezierTo(point.x + reach * .51f, point.y + bend, end.x, end.y + bend * .58f)
                }
                drawPath(fibre, ink.copy(alpha = .047f + .081f * strain), style = Stroke(.66.dp.toPx()))
            }
        }
        if (level <= .008f) return@Canvas
        val edge = minOf(size.width * .5f, radius * .3f)
        val within = Offset(finger.x.coerceIn(edge, size.width - edge), finger.y)
        val paper = if (stronger) ink else Color(0xFFB77A5F)
        drawCircle(Brush.radialGradient(listOf(paper.copy(alpha = marked * level * .46f), Color.Transparent),
            center = within, radius = radius), radius, within)
        val tip = contact?.direction ?: 1f
        val ridge = Path().apply {
            moveTo((within.x - radius * .72f * tip).coerceIn(0f, size.width), within.y)
            cubicTo(within.x - 1.dp.toPx() * tip, within.y - radius * .46f,
                within.x + radius * .28f * tip, within.y + radius * .33f,
                (within.x + radius * .63f * tip).coerceIn(0f, size.width), within.y - radius * .1f)
        }
        drawPath(ridge, paper.copy(alpha = level * (if (stronger) .87f else .53f)),
            style = Stroke((if (stronger) 1.5.dp else .85.dp).toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round))
    }
}

/** Observe rather than consume: a thread that cannot scroll can otherwise
 * deliver a release from an abandoned vertical press to its click handler. */
private fun Modifier.threadMagicTapFence(id: String, content: String, enabled: Boolean,
                                          inhibitTapUntil: (Long) -> Unit): Modifier = composed {
    val inhibit by rememberUpdatedState(inhibitTapUntil)
    if (!enabled) this else pointerInput(id, content) {
        awaitEachGesture {
            val first = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
            inhibit(0L)
            var moved = false
            try {
                while (true) {
                    val event = awaitPointerEvent(PointerEventPass.Initial)
                    val tracked = event.changes.firstOrNull { it.id == first.id }
                    if (!moved && (tracked == null || event.changes.any { it.id != first.id && it.pressed } ||
                            (tracked.position - first.position).getDistance() >= viewConfiguration.touchSlop)) {
                        moved = true
                        inhibit(Long.MAX_VALUE)
                    }
                    if (event.changes.none { it.pressed }) break
                }
            } finally {
                if (moved) inhibit(android.os.SystemClock.uptimeMillis() + 160L)
            }
        }
    }
}

private fun Modifier.magicRevealSwipe(
    id: String,
    content: String,
    enabled: Boolean,
    sensitivity: MagicGestureSensitivity,
    onReveal: () -> Unit,
    progress: (Float) -> Unit = {},
    contact: ((MagicVeilContact?) -> Unit)? = null,
    preciseThread: Boolean = false,
): Modifier = composed {
    val commit by rememberUpdatedState(onReveal)
    val preview by rememberUpdatedState(progress)
    val mark by rememberUpdatedState(contact)
    if (!enabled) this else pointerInput(id, content, sensitivity, preciseThread) {
        val threshold = sensitivity.swipeDp.dp.toPx()
        try {
            awaitEachGesture {
                val first = awaitFirstDown(requireUnconsumed = false)
                val kinetics = TouchKinetics(first.position, first.uptimeMillis)
                var horizontal = false
                try {
                    while (true) {
                        val change = awaitPointerEvent().changes.singleOrNull()?.takeIf { it.id == first.id } ?: break
                        if (change.isConsumed) break
                        val delta = change.position - first.position
                        val dx = abs(delta.x); val dy = abs(delta.y)
                        if (!horizontal) {
                            if (!change.pressed) break
                            val slop = viewConfiguration.touchSlop
                            if (preciseThread) {
                                // The first beyond-slop sample decides once, even
                                // when its horizontal component alone is smaller.
                                if (delta.getDistance() < slop) continue
                                if (dx <= 1.25f * dy) break
                            } else {
                                if (dy >= slop && dy >= dx) break
                                if (dx < slop || dx <= 1.25f * dy) continue
                            }
                            horizontal = true
                        }
                        val amount = if (dx > 1.25f * dy) (dx / threshold).coerceIn(0f, 1f) else 0f
                        preview(amount)
                        val width = size.width.coerceAtLeast(1).toFloat()
                        val height = size.height.coerceAtLeast(1).toFloat()
                        val speed = kinetics.move(change.position, change.uptimeMillis, width * 14f).getDistance()
                        if (preciseThread && amount <= 0f) mark?.invoke(null)
                        else mark?.invoke(MagicVeilContact(
                            (change.position.x / width).coerceIn(0f, 1f), (change.position.y / height).coerceIn(0f, 1f),
                            (speed / (width * 8f)).coerceIn(0f, 1f), if (delta.x < 0) -1f else 1f))
                        change.consume()
                        if (!change.pressed) {
                            if (amount >= 1f) commit()
                            break
                        }
                    }
                } finally { preview(0f); mark?.invoke(null) }
            }
        } finally { preview(0f); mark?.invoke(null) }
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
