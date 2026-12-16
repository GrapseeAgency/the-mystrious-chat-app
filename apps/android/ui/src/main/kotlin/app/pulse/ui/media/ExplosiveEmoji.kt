package app.pulse.ui.media

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.LocalIndication
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.PressInteraction
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalWindowInfo
import androidx.compose.ui.unit.IntSize
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.delay
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.ui.LocalPulseGentleMotion
import app.pulse.ui.LocalPulseReducedMotion
import app.pulse.ui.PulseMotionGate
import kotlin.math.*

private enum class BurstInk(val light: Color, val depth: Color) {
    Petal(Color(0xFFFFCDDF), Color(0xFFD277A1)),
    Current(Color(0xFFB7F3FF), Color(0xFF68BBEB)),
    Facet(Color(0xFFFFDF9B), Color(0xFFDE8F54)),
}

private fun emojiInk(emoji: String) = when (emoji) {
    "❤️", "😍", "🌸", "🫶" -> BurstInk.Petal
    "🌊", "🥹", "💫" -> BurstInk.Current
    else -> BurstInk.Facet
}

private data class BurstPress(val contact: PressInteraction.Press, val at: Long, val lifted: Long? = null)

/** Local reaction to a signed emoji: a quick tap, or a held charge released into real spring artwork. */
@Composable
fun ExplosiveEmoji(emoji: String, color: Color, expiresAtMs: Long? = null) {
    var replay by remember(emoji) { mutableIntStateOf(0) }
    val lifecycle by LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val window = LocalWindowInfo.current
    val focused = window.isWindowFocused
    var expired by remember(expiresAtMs) { mutableStateOf(false) }
    fun inTime() = !expired && (expiresAtMs == null || System.currentTimeMillis() < expiresAtMs)
    LaunchedEffect(expiresAtMs, lifecycle, focused) {
        val deadline = expiresAtMs ?: return@LaunchedEffect
        if (lifecycle != Lifecycle.State.RESUMED || !focused) return@LaunchedEffect
        while (true) {
            val remaining = deadline - System.currentTimeMillis()
            if (remaining <= 0) { expired = true; break }
            delay(remaining.coerceAtMost(60_000L))
        }
    }
    if (!inTime()) {
        Text("Explosive emoji unavailable", color = color, fontSize = 12.sp)
        return
    }
    val motion = lifecycle == Lifecycle.State.RESUMED && focused &&
        !LocalPulseReducedMotion.current && !PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val ink = remember(emoji) { emojiInk(emoji) }
    val interactions = remember(emoji) { MutableInteractionSource() }
    var pressed by remember(emoji) { mutableStateOf<BurstPress?>(null) }
    var bounds by remember { mutableStateOf(IntSize.Zero) }
    var pivot by remember(emoji) { mutableStateOf(Offset(.50f, .46f)) }
    var strength by remember(emoji) { mutableFloatStateOf(0f) }
    var direction by remember(emoji) { mutableStateOf(Offset.Zero) }
    var pulled by remember(emoji) { mutableStateOf(false) }
    var drift by remember(emoji) { mutableStateOf(Offset.Zero) }
    var settle by remember(emoji) { mutableStateOf<ContactReturn?>(null) }
    var ignoreTapBefore by remember(emoji) { mutableLongStateOf(0L) }
    val charge = remember(emoji) { Animatable(0f) }
    val phase = remember(emoji) { Animatable(1f) }
    LaunchedEffect(interactions, motion) {
        if (!motion) { pressed = null; replay = 0; pulled = false; drift = Offset.Zero; settle = null }
        interactions.interactions.collect { event ->
            when (event) {
                is PressInteraction.Press -> if (motion) {
                    pressed = BurstPress(event, android.os.SystemClock.elapsedRealtime())
                }
                is PressInteraction.Release -> pressed?.takeIf { it.contact === event.press }?.let {
                    pressed = it.copy(lifted = android.os.SystemClock.elapsedRealtime())
                }
                is PressInteraction.Cancel -> if (pressed?.contact === event.press) pressed = null
                else -> Unit
            }
        }
    }
    val held = motion && (pulled || pressed?.let { it.lifted == null } == true)
    LaunchedEffect(held) {
        charge.snapTo(0f)
        if (held) charge.animateTo(1f, tween(520, easing = LinearEasing))
    }
    LaunchedEffect(replay, motion, gentle) {
        if (replay == 0 || !motion) { phase.snapTo(1f); return@LaunchedEffect }
        phase.snapTo(0f)
        phase.animateTo(1f, tween(if (gentle) 560 else (830 + 170 * strength).toInt(), easing = LinearEasing))
    }
    LaunchedEffect(settle, motion, gentle) {
        val back = settle ?: return@LaunchedEffect
        if (!motion) return@LaunchedEffect
        val start = withFrameNanos { it }
        var elapsed = 0f
        while (elapsed < .4f && settle === back) {
            withFrameNanos { now ->
                elapsed = (now - start) / 1_000_000_000f
                drift = back.displacement(elapsed)
            }
        }
        if (settle === back) { drift = Offset.Zero; settle = null }
    }

    fun launch(contact: Offset?, impulse: Offset, hold: Long) {
        if (!inTime() || !window.isWindowFocused || lifecycle != Lifecycle.State.RESUMED) return
        pivot = contact?.takeIf { it.x.isFinite() && it.y.isFinite() && bounds.width > 0 && bounds.height > 0 }
            ?.let { Offset((it.x / bounds.width).coerceIn(.22f, .78f), (it.y / bounds.height).coerceIn(.24f, .70f)) }
            ?: Offset(.50f, .46f)
        val unit = bounds.width.coerceAtLeast(1) * 3.2f
        direction = if (motion) Offset((impulse.x / unit).coerceIn(-1f, 1f), (impulse.y / unit).coerceIn(-1f, 1f)) else Offset.Zero
        strength = (hold / 520f + direction.getDistance() * .18f).coerceIn(0f, 1f)
        pressed = null
        replay++
    }

    val currentLaunch by rememberUpdatedState<(Offset?, Offset, Long) -> Unit>(::launch)
    val pull = if (!motion) Modifier else Modifier.pointerInput(emoji, expiresAtMs, gentle) {
        awaitEachGesture {
            val down = awaitFirstDown(requireUnconsumed = false)
            val hand = TouchKinetics(down.position, down.uptimeMillis)
            var claimed = false
            var releaseSpeed = Offset.Zero
            try {
                while (true) {
                    val change = awaitPointerEvent().changes.singleOrNull()?.takeIf { it.id == down.id } ?: break
                    if (change.isConsumed) break
                    val displacement = change.position - down.position
                    val across = abs(displacement.x)
                    val downwards = abs(displacement.y)
                    if (!claimed) {
                        if (!change.pressed || (downwards >= viewConfiguration.touchSlop && across <= 1.2f * downwards)) break
                        if (across < viewConfiguration.touchSlop || across <= 1.2f * downwards) continue
                        claimed = true; pulled = true; settle = null
                    }
                    change.consume()
                    drift = Offset((displacement.x * .30f).coerceIn(-.22f * size.width, .22f * size.width),
                        (displacement.y * .24f).coerceIn(-.16f * size.height, .16f * size.height))
                    if (change.pressed) hand.move(change.position, change.uptimeMillis, size.width * 14f)
                    else {
                        releaseSpeed = hand.release(change.uptimeMillis)
                        val local = change.position
                        if (local.x in 0f..size.width.toFloat() && local.y in 0f..size.height.toFloat()) {
                            currentLaunch(local, releaseSpeed, change.uptimeMillis - down.uptimeMillis)
                        }
                        break
                    }
                }
            } finally {
                if (claimed) {
                    pulled = false
                    ignoreTapBefore = android.os.SystemClock.elapsedRealtime() + 175
                    settle = ContactReturn(drift, releaseSpeed * .23f, if (gentle) 24f else 17f)
                }
            }
        }
    }
    Box(
        Modifier.size(148.dp, 122.dp).onSizeChanged { bounds = it }
            .clickable(interactionSource = interactions, indication = LocalIndication.current,
                role = Role.Button, onClickLabel = "Burst emoji") {
                val now = android.os.SystemClock.elapsedRealtime()
                if (now < ignoreTapBefore || pulled) return@clickable
                val sample = pressed?.takeIf { motion && (it.lifted == null || now - it.lifted <= 180L) }
                launch(sample?.contact?.pressPosition, Offset.Zero, sample?.let { (it.lifted ?: now) - it.at } ?: 0)
            }.then(pull), contentAlignment = Alignment.Center,
    ) {
        val inFlight = motion && phase.value < 1f
        if (held || inFlight || (!motion && replay % 2 == 1)) Canvas(Modifier.matchParentSize()) {
            val t = if (motion) phase.value else .65f
            val origin = Offset(size.width * pivot.x, size.height * pivot.y)
            if (held && charge.value > 0) {
                val iris = 22.dp.toPx() + charge.value * 10.dp.toPx()
                val rest = Offset(size.width * .5f, size.height * .46f)
                val core = rest + drift
                if (pulled && drift.getDistance() > 1.dp.toPx()) {
                    val tether = Path().apply {
                        moveTo(rest.x, rest.y)
                        quadraticBezierTo(rest.x + drift.x * .44f, rest.y + drift.y * .4f + 5.dp.toPx(), core.x, core.y)
                    }
                    drawPath(tether, ink.light.copy(alpha = .38f + .36f * charge.value), style = Stroke(1.2.dp.toPx(), cap = StrokeCap.Round))
                }
                drawCircle(ink.depth.copy(alpha = .16f), radius = iris, center = core, style = Stroke(1.dp.toPx()))
                drawArc(ink.light.copy(alpha = .85f), startAngle = -90f, sweepAngle = charge.value * 360f,
                    useCenter = false, topLeft = core - Offset(iris, iris),
                    size = androidx.compose.ui.geometry.Size(iris * 2, iris * 2),
                    style = Stroke(1.7.dp.toPx(), cap = StrokeCap.Round))
            }
            if (inFlight || (!motion && replay % 2 == 1)) {
                val distance = (1 - (1 - t).pow(3)) * size.minDimension
                val glow = if (motion) sin(PI * t).toFloat().coerceAtLeast(0f) else .85f
                if (motion && !gentle) {
                    val radius = (16.dp.toPx() + distance * (.34f + .10f * strength)).coerceAtLeast(1f)
                    drawCircle(Brush.radialGradient(listOf(ink.depth.copy(alpha = .30f * glow), Color.Transparent),
                        center = origin, radius = radius), radius, origin)
                }
                for (i in 0 until (if (gentle || !motion) 5 else 9 + (strength * 4).toInt())) {
                    val angle = i * 2.399963 + (replay % 11) * .43
                    val unit = Offset(cos(angle).toFloat(), sin(angle).toFloat())
                    val tangent = Offset(-unit.y, unit.x)
                    val span = distance * (if (gentle || !motion) .27f else .37f + .035f * (i % 4) + strength * .075f)
                    val carried = if (motion) direction * (distance * (.29f + .09f * strength)) else Offset.Zero
                    val tip = origin + Offset(unit.x * span, unit.y * span * .72f) + carried + Offset(0f, size.height * .05f * t * t)
                    val length = (4.dp.toPx() + 5.dp.toPx() * glow) * (1f + strength * .18f)
                    val width = length * (if (i % 2 == 0) .32f else .21f)
                    val base = tip - unit * length
                    val lit = (if (i % 3 == 0) color else ink.light).copy(alpha = .83f * glow)
                    val deep = ink.depth.copy(alpha = .64f * glow)
                    val shape = Path().apply {
                        moveTo(base.x, base.y)
                        if (ink == BurstInk.Current) {
                            val bend = base + unit * (.62f * length) + tangent * (width * 2)
                            quadraticBezierTo(bend.x, bend.y, tip.x, tip.y)
                        } else if (ink == BurstInk.Petal) {
                            val first = base + tangent * width
                            val crown = tip + tangent * width
                            cubicTo(first.x, first.y, crown.x, crown.y, tip.x, tip.y)
                            val back = tip - tangent * width * 1.6f
                            val stem = base - tangent * width
                            cubicTo(back.x, back.y, stem.x, stem.y, base.x, base.y)
                            close()
                        } else {
                            val shoulder = base + unit * (length * .72f) + tangent * width
                            lineTo(shoulder.x, shoulder.y)
                            lineTo(tip.x, tip.y)
                            val heel = base + unit * (length * .43f) - tangent * width
                            lineTo(heel.x, heel.y)
                            close()
                        }
                    }
                    if (ink == BurstInk.Current) drawPath(shape, lit, style = Stroke(1.5.dp.toPx(), cap = StrokeCap.Round))
                    else {
                        drawPath(shape, deep)
                        drawLine(lit, base, tip, .85.dp.toPx(), StrokeCap.Round)
                    }
                }
            }
        }
        Text(emoji, fontSize = 40.sp, modifier = Modifier.graphicsLayer {
            val p = if (motion) phase.value else 1f
            val bump = 1f + .15f * sin(3f * PI.toFloat() * p) * (1 - p) + .12f * charge.value
            translationX = drift.x
            translationY = drift.y
            rotationZ = (drift.x / 3.6f).coerceIn(-9f, 9f)
            scaleX = bump
            scaleY = bump
        })
        Text(if (motion) "Pull sideways or tap" else if (replay % 2 == 0) "Show burst" else "Burst shown",
            color = color, fontSize = 11.sp, modifier = Modifier.align(Alignment.BottomCenter))
    }
}

@Composable
fun ExplosiveEmojiPicker(color: androidx.compose.ui.graphics.Color, enabled: Boolean, onPick: (String) -> Unit) {
    val lifecycle = LocalLifecycleOwner.current
    val phase by lifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    var selection by remember(enabled) { mutableStateOf<String?>(null) }
    val canChoose = enabled && phase.isAtLeast(Lifecycle.State.RESUMED)
    LaunchedEffect(canChoose) { if (!canChoose) selection = null }
    androidx.compose.foundation.layout.Column {
        Text("Explosive emoji · choose to try", fontSize = 13.sp, color = color)
        androidx.compose.foundation.layout.Row(Modifier.horizontalScroll(rememberScrollState())) {
            app.pulse.protocol.PulseWave7Logic.popEmoji.forEach { emoji ->
                Box(Modifier.size(50.dp).clickable(enabled = canChoose, role = Role.Button,
                    onClickLabel = "Try explosive emoji", onClick = { selection = emoji }),
                    contentAlignment = Alignment.Center) { Text(emoji, fontSize = 27.sp) }
            }
        }
        val selected = selection
        if (canChoose && selected != null) {
            key(selected) { ExplosiveEmoji(selected, color) }
            androidx.compose.foundation.layout.Row(Modifier.horizontalScroll(rememberScrollState())) {
                Text("Send $selected", color = color, fontSize = 14.sp,
                    modifier = Modifier.heightIn(min = 48.dp).clickable(role = Role.Button) {
                        if (selection == selected && enabled && lifecycle.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) {
                            selection = null
                            onPick(selected)
                        }
                    }.padding(12.dp))
                Text("Cancel", color = color, fontSize = 14.sp,
                    modifier = Modifier.heightIn(min = 48.dp).clickable(role = Role.Button) { selection = null }.padding(12.dp))
            }
        }
    }
}
