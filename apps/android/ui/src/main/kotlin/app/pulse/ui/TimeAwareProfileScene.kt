package app.pulse.ui

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.os.SystemClock
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Paint
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.res.imageResource
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.scale as scalePaint
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.unit.IntSize
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import kotlin.math.PI
import kotlin.math.hypot
import kotlin.math.pow
import kotlin.math.roundToInt
import kotlin.math.sin

/** Private visual clock. The existing phase labels and wall-clock interruptions remain authoritative. */
private data class SkyClock(val civil: java.time.ZonedDateTime, val stamp: Long) {
    fun minute(running: Boolean, visible: Boolean): Double {
        val age = (SystemClock.elapsedRealtimeNanos() - stamp) / 1_000_000_000.0
        // If drawing resumes before the clock effect, do not show the old horizon for a frame.
        if (visible && age > 65.0) return now().minute(running = false, visible = false)
        val anchor = civil.hour * 60.0 + civil.minute + civil.second / 60.0 + civil.nano / 60_000_000_000.0
        val elapsed = if (running) age.coerceIn(0.0, 65.0) / 60.0 else 0.0
        return (anchor + elapsed) % 1440.0
    }

    companion object {
        fun now() = SkyClock(java.time.ZonedDateTime.now(), SystemClock.elapsedRealtimeNanos())
    }
}

private data class SkyKey(val minute: Int, val pigments: IntArray)

// Zenith, high sky, horizon, far ridge, foreground, light, ice-cloud tint.
// The first/last entries are identical, so midnight is not a palette boundary.
private val skyKeys = listOf(
    SkyKey(0, intArrayOf(0x0C1730, 0x182A48, 0x2B3D60, 0x2C4156, 0x182A3F, 0xE9ECDB, 0x839BBC)),
    SkyKey(248, intArrayOf(0x101D37, 0x26354F, 0x4C405F, 0x34445A, 0x1C2D40, 0xECE9D7, 0x8A92B5)),
    SkyKey(300, intArrayOf(0x263A55, 0x526184, 0xB4726C, 0x47586A, 0x283B4A, 0xFBD7A1, 0xC4A3A1)),
    SkyKey(380, intArrayOf(0x476D90, 0x94A4BA, 0xF3BE87, 0x5F786F, 0x334F4C, 0xFFF0B4, 0xFCE2C1)),
    SkyKey(520, intArrayOf(0x487FAF, 0x8CB5CF, 0xE5D9BF, 0x709B89, 0x466B60, 0xFFF8D9, 0xEDF2E3)),
    SkyKey(600, intArrayOf(0x377BAC, 0x7BB0D1, 0xC9E1DE, 0x749E8C, 0x426F61, 0xFFF9DE, 0xE7F1EE)),
    SkyKey(800, intArrayOf(0x397CAA, 0x82B4D0, 0xD9E5DD, 0x769E88, 0x426B5D, 0xFFF8DC, 0xEEF4E8)),
    SkyKey(960, intArrayOf(0x4D7DA4, 0x9CB2C2, 0xE9D1AD, 0x7F9A83, 0x486D60, 0xFFF1BB, 0xF6E9CD)),
    SkyKey(1020, intArrayOf(0x5D749A, 0xA6A9B5, 0xF1AD75, 0x83917E, 0x456057, 0xFFE0A2, 0xF9D6B8)),
    SkyKey(1110, intArrayOf(0x505B83, 0xAEA0AB, 0xE99670, 0x776C70, 0x404A52, 0xFFCB91, 0xF7BFAC)),
    SkyKey(1170, intArrayOf(0x2C355B, 0x5E5474, 0xAF686E, 0x624953, 0x303748, 0xFDB482, 0xDC9FA7)),
    SkyKey(1200, intArrayOf(0x192747, 0x394161, 0x604B6A, 0x474853, 0x252E43, 0xF1D5AF, 0xA4A8C4)),
    SkyKey(1260, intArrayOf(0x15213E, 0x303A58, 0x4E4B6D, 0x404456, 0x212D43, 0xEFE3CE, 0x9CA9C6)),
    SkyKey(1330, intArrayOf(0x111D38, 0x293A5B, 0x404A70, 0x3A4660, 0x203149, 0xEDEADB, 0x91A2C4)),
    SkyKey(1440, intArrayOf(0x0C1730, 0x182A48, 0x2B3D60, 0x2C4156, 0x182A3F, 0xE9ECDB, 0x839BBC)),
)

private val skyStars = listOf(
    .067f to .14f, .15f to .30f, .24f to .11f, .35f to .25f, .43f to .10f,
    .52f to .36f, .68f to .19f, .77f to .15f, .87f to .32f, .94f to .09f,
)

private fun skyCurve(a: Double, b: Double, t: Double): Double {
    val f = ((t - a) / (b - a)).coerceIn(0.0, 1.0)
    return f * f * (3.0 - 2.0 * f)
}

private fun skyWindow(t: Double, inStart: Double, inEnd: Double, outStart: Double, outEnd: Double) =
    skyCurve(inStart, inEnd, t) * (1.0 - skyCurve(outStart, outEnd, t))

private fun skyPalette(minute: Double): List<Color> {
    val end = skyKeys.indexOfFirst { minute < it.minute }.coerceAtLeast(1)
    val a = skyKeys[end - 1]
    val b = skyKeys[end]
    val mix = skyCurve(a.minute.toDouble(), b.minute.toDouble(), minute)
    fun linear(c: Int): Double {
        val v = c / 255.0
        return if (v <= .04045) v / 12.92 else ((v + .055) / 1.055).pow(2.4)
    }
    fun channel(x: Int, y: Int, shift: Int): Float {
        val v = linear((x shr shift) and 255)
        val w = linear((y shr shift) and 255)
        val light = v + mix * (w - v)
        return (if (light <= .0031308) 12.92 * light else 1.055 * light.pow(1.0 / 2.4) - .055).toFloat()
    }
    return List(a.pigments.size) { i ->
        val x = a.pigments[i]
        val y = b.pigments[i]
        Color(channel(x, y, 16), channel(x, y, 8), channel(x, y, 0))
    }
}

private data class SkyLight(
    val sunX: Float, val sunY: Float, val sun: Float, val moonX: Float, val moonY: Float, val moon: Float,
    val stars: Float, val swallows: Float, val hazeX: Float, val haze: Float, val cloud: Float,
)

private fun skyLight(minute: Double): SkyLight {
    fun age(start: Double) = (minute - start + 1440.0) % 1440.0
    val solarAge = age(300.0)
    val lunarAge = age(1135.0)
    // Advance the illustrated sunset only after 16:00; dawn follows the original arc.
    val solarTrack = solarAge + 90.0 * skyCurve(660.0, 870.0, solarAge)
    val solar = (solarTrack / 960.0).coerceIn(0.0, 1.0)
    // An early crescent clears the scenery by 20:00 and rejoins the original
    // overnight arc before dawn. Neither disc is visible when its arc resets.
    val moonHandoff = skyCurve(100.0, 440.0, lunarAge)
    val lunar = ((lunarAge - 125.0 * moonHandoff) / 480.0).coerceIn(0.0, 1.0)
    val moonRise = lunar + .17 * sin(PI * lunar) * (1.0 - moonHandoff)
    val moonAcross = .10 + .72 * lunar + .08 * moonHandoff * (1.0 - lunar)
    val sunHeight = sin(PI * solar)
    val moonHeight = sin(PI * moonRise)
    val sun = skyWindow(solarTrack, 0.0, 56.0, 908.0, 960.0)
    val moon = skyWindow(lunarAge, 0.0, 67.0, 543.0, 605.0)
    val stars = skyWindow(age(1150.0), 0.0, 95.0, 513.0, 590.0)
    val swallows = skyWindow(solarAge, 4.0, 49.0, 258.0, 336.0)
    val dawn = skyWindow(age(255.0), 0.0, 102.0, 166.0, 271.0)
    val dusk = skyWindow(age(990.0), 0.0, 123.0, 208.0, 338.0)
    // The twilight light is independent of the invisible discs' reset positions.
    val east = .15 + .18 * skyCurve(22.0, 270.0, age(255.0))
    val west = .64 + .19 * skyCurve(38.0, 337.0, age(990.0))
    val hazeX = if (dawn + dusk > 0.0) (dawn * east + dusk * west) / (dawn + dusk) else .5
    val dayVeil = skyWindow(age(270.0), 0.0, 176.0, 885.0, 1087.0)
    return SkyLight(
        (.12 + .76 * solar).toFloat(), (.815 - .65 * sunHeight).toFloat(), sun.toFloat(),
        moonAcross.toFloat(), (.695 - .49 * moonHeight).toFloat(), moon.toFloat(),
        stars.toFloat(), swallows.toFloat(), hazeX.toFloat(), (.27 * maxOf(dawn, dusk)).toFloat(),
        (.29 + .29 * dayVeil).toFloat(),
    )
}

private fun DrawScope.skyGlow(center: Offset, radius: Float, ink: Color, gain: Float) {
    if (gain <= .001f || radius <= 0f) return
    drawCircle(Brush.radialGradient(
        0f to ink.copy(alpha = gain), .30f to ink.copy(alpha = gain * .54f),
        .64f to ink.copy(alpha = gain * .14f), 1f to ink.copy(alpha = 0f),
        center = center, radius = radius,
    ), radius = radius, center = center)
}

// Grade only the authored cloud alpha, not the sky or the already-painted
// discs behind it. Brightness follows both the sun and the lingering twilight.
private data class CirrusLight(
    val warmX: Float, val warmRadius: Float, val warm: Float, val ember: Float, val moon: Float,
)

private fun cirrusLight(light: SkyLight): CirrusLight {
    val lowSun = skyCurve(.35, .77, light.sunY.toDouble()).toFloat()
    val warmSun = light.sun * (.055f + .225f * lowSun)
    val warmHaze = light.haze * .30f
    val total = warmSun + warmHaze
    val center = if (total > 0f) (light.sunX * warmSun + light.hazeX * warmHaze) / total else .5f
    val cool = light.moon * .13f * (1f - skyCurve(.03, .22, warmSun.toDouble()).toFloat())
    return CirrusLight(center, .34f + .10f * lowSun, total.coerceAtMost(.34f), .12f + .62f * lowSun, cool)
}

private fun DrawScope.cirrusReflection(bounds: Rect, center: Float, span: Float, color: Color, gain: Float) {
    if (gain <= .001f) return
    val edge = color.copy(alpha = 0f)
    drawRect(Brush.horizontalGradient(
        0f to edge, .25f to color.copy(alpha = gain * .36f), .5f to color.copy(alpha = gain),
        .75f to color.copy(alpha = gain * .36f), 1f to edge,
        startX = center - span, endX = center + span,
    ), topLeft = Offset(bounds.left, bounds.top), size = Size(bounds.width, bounds.height),
        blendMode = BlendMode.SrcAtop)
}

private fun DrawScope.drawSkySwallows(altitude: Float, clock: Double, moving: Boolean, scale: Float, ink: Color, strong: Boolean) {
    if (altitude <= .001f) return
    val w = size.width
    val h = size.height
    repeat(3) { index ->
        val i = index.toDouble()
        val progress = if (moving) ((clock + 5.6 - i * 1.57) % 34.0 + 34.0) % 34.0 / 34.0
            else .30 - i * .066
        val crest = sin(PI * progress)
        val x = w * (-.135 + 1.27 * progress).toFloat()
        val y = h * (.418 - .142 * crest + i * .037 +
            if (moving) .008 * sin(clock * .90 + i * .68) else 0.0).toFloat()
        val glide = .27 + .73 * skyCurve(-.45, .71, sin(clock * .81 + i * 1.17))
        val wing = if (moving) glide * sin(clock * (5.1 + .40 * i) + .92 * i) else .18 - .11 * i
        val feather = (wing * 2.6).toFloat()
        val span = scale * (1f - index * .16f)
        val roll = (.11 * (progress - .40) + if (moving) .075 * sin(clock * .76 + i) else 0.0).toFloat()
        val bird = Path().apply {
            fun p(px: Float, py: Float) = Offset(x + (px - py * roll) * span, y + (py + px * roll) * span)
            fun at(px: Float, py: Float) { val q = p(px, py); moveTo(q.x, q.y) }
            fun line(px: Float, py: Float) { val q = p(px, py); lineTo(q.x, q.y) }
            fun curve(cx: Float, cy: Float, px: Float, py: Float) {
                val c = p(cx, cy); val q = p(px, py)
                quadraticBezierTo(c.x, c.y, q.x, q.y)
            }
            at(8f, -.45f); curve(4f, -2.2f, 1.1f, -1.35f)
            curve(-2.1f, -5.1f + feather, -7.8f, -6.1f + feather)
            curve(-3.4f, -2.7f + feather * .45f, -2.9f, -.45f)
            line(-9.7f, 2.9f); line(-5.6f, 2f); line(-8.6f, 5.2f)
            curve(-3.9f, 3.7f, -.8f, 1.8f)
            curve(2.7f, 4.9f - feather, 5.8f, 5.6f - feather)
            curve(4.5f, 2.1f - feather * .44f, 3.4f, .65f)
            curve(6f, .06f, 8f, -.45f); close()
        }
        drawPath(bird, ink.copy(alpha = altitude * (if (strong) .96f else .78f - index * .115f)))
    }
}

/** Original Blender relief for the classic horizon; the sky still owns its live tint. */
private data class ProfileRidgeArt(
    val far: ImageBitmap, val farLight: ImageBitmap, val near: ImageBitmap, val nearLight: ImageBitmap,
)

private fun DrawScope.drawProfileRidge(
    mask: ImageBitmap, exposed: ImageBitmap, base: Color, light: Color, lightGain: Float,
) {
    val viewport = IntSize(size.width.roundToInt(), size.height.roundToInt())
    drawImage(mask, dstSize = viewport, colorFilter = ColorFilter.tint(base))
    drawImage(exposed, dstSize = viewport, alpha = lightGain, colorFilter = ColorFilter.tint(light))
}

private val profileClockActions = listOf(
    Intent.ACTION_TIME_CHANGED, Intent.ACTION_TIMEZONE_CHANGED, Intent.ACTION_DATE_CHANGED,
)

/** Local-clock scene. Motion runs only in a resumed profile and respects reduced motion. */
@Composable
fun TimeAwareProfileScene(theme: String = "classic", allowsMotion: Boolean = true, interactive: Boolean = false, atmosphere: String = "natural") {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val resumed = lifecycleState.isAtLeast(Lifecycle.State.RESUMED)
    val reduceMotion = LocalPulseReducedMotion.current || PulseMotionGate.quiet
    val gentle = LocalPulseGentleMotion.current
    val raisedContrast = LocalPulseHighContrast.current
    val cirrus = if (raisedContrast) null else ImageBitmap.imageResource(R.drawable.profile_cirrus)
    val lunarPlate = ImageBitmap.imageResource(R.drawable.profile_moon_lunar)
    val ridgeArt = if (theme == "classic" && !raisedContrast) ProfileRidgeArt(
        ImageBitmap.imageResource(R.drawable.profile_ridge_far_silhouette),
        ImageBitmap.imageResource(R.drawable.profile_ridge_far_light),
        ImageBitmap.imageResource(R.drawable.profile_ridge_near_silhouette),
        ImageBitmap.imageResource(R.drawable.profile_ridge_near_light),
    ) else null
    val context = LocalContext.current
    var skyClock by remember { mutableStateOf(SkyClock.now()) }
    val phaseOfDay = ProfileDayPhase.forHour(skyClock.civil.hour)
    var systemClockChange by remember { mutableStateOf(0L) }
    var frameSeconds by remember { mutableStateOf(0.0) }
    var onScreen by remember { mutableStateOf(false) }
    var openingUsed by rememberSaveable { mutableStateOf(false) }
    var openingAge by remember { mutableStateOf<Double?>(null) }

    val visibleClock = resumed && onScreen
    DisposableEffect(context, visibleClock) {
        if (!visibleClock) return@DisposableEffect onDispose {}
        val clockChanges = object : BroadcastReceiver() {
            override fun onReceive(context: Context?, intent: Intent?) {
                if (intent?.action?.let(profileClockActions::contains) == true) systemClockChange++
            }
        }
        val filter = IntentFilter().apply { profileClockActions.forEach(::addAction) }
        ContextCompat.registerReceiver(context, clockChanges, filter, ContextCompat.RECEIVER_NOT_EXPORTED)
        onDispose { context.unregisterReceiver(clockChanges) }
    }
    LaunchedEffect(visibleClock, systemClockChange) {
        if (!visibleClock) return@LaunchedEffect
        while (true) {
            val sampled = SkyClock.now()
            val now = sampled.civil
            skyClock = sampled
            // Wake on a local-clock minute only while the scene is visible.
            val toMinute = 60_000L - now.second * 1_000L - now.nano / 1_000_000
            kotlinx.coroutines.delay(minOf(toMinute, ProfileDayPhase.millisUntilNext(now)).coerceAtLeast(1L))
        }
    }
    val animate = allowsMotion && !reduceMotion && resumed && onScreen
    LaunchedEffect(animate, gentle, allowsMotion, reduceMotion, raisedContrast) {
        openingAge = null
        if (!allowsMotion || reduceMotion || raisedContrast) openingUsed = true
        if (!animate) return@LaunchedEffect
        val claimOpening = !openingUsed
        openingUsed = true
        if (claimOpening) openingAge = 0.0
        val carried = frameSeconds
        val rate = if (gentle) .52 else 1.0
        val start = withFrameNanos { it }
        while (true) {
            val elapsed = withFrameNanos { (it - start) / 1_000_000_000.0 }
            frameSeconds = carried + elapsed * rate
            if (claimOpening && openingAge != null) openingAge = elapsed.takeIf { it < 1.15 }
            kotlinx.coroutines.delay(40)
        }
    }
    val panning = interactive && animate && theme != "classic"
    val panoramaScaleX = if (panning) 1.10f else 1f
    var pan by remember(theme, panning) { mutableStateOf(0f) }
    val semantics = Modifier.semantics {
        contentDescription = if (panning) "Interactive profile scene" else "Profile scene"
        stateDescription = phaseOfDay.name
        if (panning) {
            customActions = listOf(
                CustomAccessibilityAction("Look left") { pan = (pan + 0.02f).coerceIn(-0.04f, 0.04f); true },
                CustomAccessibilityAction("Look right") { pan = (pan - 0.02f).coerceIn(-0.04f, 0.04f); true },
                CustomAccessibilityAction("Center scene") { pan = 0f; true },
            )
        }
    }
    val gesture = if (panning) Modifier.pointerInput(theme) {
        detectHorizontalDragGestures { change, delta ->
            change.consume()
            pan = (pan + delta / size.width.coerceAtLeast(1) * .22f).coerceIn(-.04f, .04f)
        }
    } else Modifier
    Box(Modifier.fillMaxSize().clipToBounds()
        .onGloballyPositioned { coordinates ->
            val visible = coordinates.boundsInWindow()
            onScreen = visible.width > 1f && visible.height > 1f
        }.then(semantics).then(gesture)) {
    Canvas(Modifier.fillMaxSize().graphicsLayer {
        // The overscan covers the widest foreground displacement at either edge.
        scaleX = panoramaScaleX
    }) {
        val phase = if (animate) frameSeconds else 0.0
        val opening = if (animate) profileOpeningLift(openingAge) * (if (gentle) .45f else 1f) else 0f
        val minute = skyClock.minute(animate, visibleClock)
        val scene = skyPalette(minute)
        val light = skyLight(minute)
        drawRect(Brush.verticalGradient(0f to scene[0], .49f to scene[1], .86f to scene[2], 1f to scene[2]))
        val tint = when (atmosphere) {
            "mist" -> Color(0xFFB9D5E3).copy(alpha = .33f)
            "honey" -> Color(0xFFEFB66B).copy(alpha = .25f)
            "moonlit" -> Color(0xFF645A9E).copy(alpha = .36f)
            else -> Color.Transparent
        }
        if (tint != Color.Transparent) drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(listOf(tint, Color.Transparent)))
        val w = size.width
        val h = size.height
        if (w <= 1f || h <= 1f) return@Canvas
        val scale = minOf(w / 360f, h / 132f)
        val travel = if (panning) w * pan else 0f
        // Fixed optical order: atmosphere/haze, stars and discs, ice cloud, birds,
        // then the existing landscape. All lighting changes share a civil-time sample.
        translate(left = travel * .16f) {
            val sun = Offset(w * light.sunX, h * light.sunY)
            val moon = Offset(w * light.moonX, h * light.moonY)
            val moonInk = Color(0xFFE5EDF0)
            if (cirrus != null) {
                skyGlow(Offset(w * light.hazeX, h * .68f), maxOf(w * .57f, h * 1.18f), scene[2], light.haze)
                val horizonWarmth = skyCurve(.39, .83, light.sunY.toDouble()).toFloat()
                val scattered = lerp(scene[5], Color(0xFFF8A16B), horizonWarmth * .52f)
                skyGlow(sun, (49f + 19f * horizonWarmth) * scale * (1f - .055f * opening),
                    scattered, light.sun * (.21f + .14f * horizonWarmth))
                skyGlow(moon, 44f * scale, moonInk, light.moon * .17f)
            }
            if (light.stars > .001f) skyStars.forEachIndexed { index, (x, y) ->
                val i = index.toDouble()
                val flicker = if (animate && !raisedContrast)
                    .075 * sin(phase * (.38 + i * .031) + i * 2.39996) + .03 * sin(phase * .21 + i * 1.08) else 0.0
                val point = Offset(x * w, y * h)
                val distance = hypot((point.x - moon.x).toDouble(), (point.y - moon.y).toDouble())
                val clear = 1f - light.moon * (1f - skyCurve(12.0 * scale, 26.0 * scale, distance).toFloat())
                val visible = light.stars * clear * (if (raisedContrast) .93f else (.60 + flicker - (index % 3) * .049).toFloat())
                if (visible > .001f) drawCircle(moonInk.copy(alpha = visible),
                    (if (index % 3 == 0) 1.16f else .77f) * scale, point)
            }
            if (light.sun > .001f) {
                // Illustrative exposure rather than the previous large, uniform pasted disc.
                // Keep the same arc, opacity and cloud foreground across the whole day.
                val warmth = skyCurve(.39, .83, light.sunY.toDouble()).toFloat()
                val rx = scale * (8f + 1.65f * warmth)
                val ry = rx * (1f - .15f * warmth)
                val tint = scene[5]
                val bounds = Size(rx * 2, ry * 2)
                if (raisedContrast) {
                    drawOval(tint.copy(alpha = light.sun), topLeft = sun - Offset(rx, ry), size = bounds)
                } else {
                    val core = lerp(tint, Color(0xFFFFF8DB), .29f - .15f * warmth)
                    val rim = lerp(tint, Color(0xFFF09B64), .2f + .27f * warmth)
                    val disc = Brush.radialGradient(
                        0f to core, .64f to tint, .87f to rim,
                        1f to rim.copy(alpha = .18f),
                        center = sun, radius = rx,
                    )
                    drawOval(disc, topLeft = sun - Offset(rx, ry), size = bounds, alpha = light.sun)
                }
            }
            if (light.moon > .001f) {
                // NASA LRO color + LOLA relief rendered in Blender (see asset credits).
                // Keep the authored square and alpha: the orbit changes position/visibility, not its phase.
                val sizePx = (31f * scale).roundToInt().coerceAtLeast(1)
                // Cancel the panorama overscan's anisotropy around this disk only.
                // Its center still travels with the panorama and the rest of the layers.
                scalePaint(scaleX = 1f / panoramaScaleX, scaleY = 1f, pivot = moon) {
                    translate(moon.x - sizePx / 2f, moon.y - sizePx / 2f) {
                        drawImage(lunarPlate, dstSize = IntSize(sizePx, sizePx), alpha = light.moon)
                    }
                }
            }
        }
        if (cirrus != null) translate(left = travel * .38f) {
            val width = maxOf(w * 1.055f, h * 2.90f)
            val height = width * .25f
            // Constant wind time across dawn/noon/dusk. The ice bank gets the
            // current light pigment instead of switching between day/night decals.
            if (theme == "classic") {
                // Position depends on carried visible time, not opening opacity.
                // The authored alpha is clear at both sides for seamless tiling.
                val y = h * .37f - height * .46f
                val tile = width.roundToInt()
                val step = tile.toFloat()
                val shift = step * ((frameSeconds % 420.0) / 420.0).toFloat()
                val origin = (w - step) * .50f + shift
                val raster = IntSize(tile, height.roundToInt())
                val pigment = ColorFilter.tint(scene[6])
                fun paintCloud() {
                    for (index in -1..1) {
                        val x = origin + index * step
                        if (x < w && x + step > 0f) translate(x, y) {
                            drawImage(cirrus, dstSize = raster, alpha = light.cloud * (1f - .21f * opening),
                                colorFilter = pigment)
                        }
                    }
                }
                val reflection = cirrusLight(light)
                val cloudBounds = Rect(0f, y.coerceAtLeast(0f), w, (y + raster.height).coerceAtMost(h))
                if (cloudBounds.height <= 0f || (reflection.warm <= .001f && reflection.moon <= .001f)) {
                    paintCloud()
                } else {
                    val canvas = drawContext.canvas
                    canvas.saveLayer(cloudBounds, Paint())
                    try {
                        paintCloud()
                        val direct = scene[5]
                        val amber = Color(0xFFFFAC69)
                        val ember = reflection.ember
                        val warmth = Color(direct.red + (amber.red - direct.red) * ember,
                            direct.green + (amber.green - direct.green) * ember,
                            direct.blue + (amber.blue - direct.blue) * ember)
                        cirrusReflection(cloudBounds, w * reflection.warmX, w * reflection.warmRadius,
                            warmth, reflection.warm)
                        cirrusReflection(cloudBounds, w * light.moonX, w * .27f,
                            Color(0xFFC6D9F2), reflection.moon)
                    } finally {
                        canvas.restore()
                    }
                }
            } else {
                val air = if (animate) (.012 * sin(phase * .054) + .004 * sin(phase * .104)).toFloat() else 0f
                val x = (w - width) * .50f + w * (air - .013f * opening)
                val y = h * (.37f - .009f * opening) - height * .46f
                translate(x, y) {
                    drawImage(cirrus, dstSize = IntSize(width.roundToInt(), height.roundToInt()),
                        alpha = light.cloud * (1f - .21f * opening), colorFilter = ColorFilter.tint(scene[6]))
                }
            }
        }
        translate(left = travel * .48f) {
            drawSkySwallows(light.swallows, phase, animate, scale, scene[4], raisedContrast)
        }
        translate(left = travel * .62f) {
            if (ridgeArt != null) {
                drawProfileRidge(ridgeArt.far, ridgeArt.farLight, scene[3], scene[2], .3132f)
            } else {
                    val hills = androidx.compose.ui.graphics.Path().apply {
                        moveTo(0f,h*.795f); quadraticBezierTo(w*.13f,h*.50f,w*.283f,h*.697f)
                        quadraticBezierTo(w*.43f,h*.88f,w*.583f,h*.659f)
                        quadraticBezierTo(w*.78f,h*.49f,w,h*.674f)
                        lineTo(w,h); lineTo(0f,h); close()
                }
                drawPath(hills,scene[3])
            }
        }
        translate(left = travel) {
            if (ridgeArt != null) {
                drawProfileRidge(ridgeArt.near, ridgeArt.nearLight, scene[4], scene[3], .416f)
            } else {
                val land = androidx.compose.ui.graphics.Path().apply {
                    moveTo(0f,h*.879f); quadraticBezierTo(w*.18f,h*.67f,w*.347f,h*.833f)
                    quadraticBezierTo(w*.51f,h*.98f,w*.678f,h*.795f)
                    quadraticBezierTo(w*.84f,h*.65f,w,h*.818f)
                    lineTo(w,h); lineTo(0f,h); close()
                }
                drawPath(land,scene[4])
            }
            when(theme){
                "ocean"->{
                    drawRect(scene[3],topLeft=Offset(0f,h*.63f),size=androidx.compose.ui.geometry.Size(w,h*.37f))
                    repeat(5){i->
                        val y=h*(.68f+i*.07f)
                        val wave=androidx.compose.ui.graphics.Path().apply{moveTo(0f,y);repeat(4){j->quadraticBezierTo(w*(j+.5f)/4,y-h*.04f,w*(j+1)/4,y)}}
                        drawPath(wave,if(i%2==0)scene[5].copy(alpha=.55f) else scene[4],style=androidx.compose.ui.graphics.drawscope.Stroke(width=2f*scale))
                    }
                }
                "city"->{
                    val heights=listOf(32,55,42,72,48,64,35,56,42,68,37,48)
                    drawRect(scene[4],topLeft=Offset(0f,h*.8f),size=androidx.compose.ui.geometry.Size(w,h*.2f))
                    heights.forEachIndexed{i,v->
                        val bh=v*h/132f;val left=w*(i+.08f)/12;val top=h*.833f-bh
                        drawRect(scene[if(i%2==0)3 else 4],Offset(left,top),androidx.compose.ui.geometry.Size(w*.069f,bh))
                        repeat(v/12){j->drawRect(scene[5].copy(alpha=.65f),Offset(left+w*.018f,top+h*(.045f+j*.09f)),androidx.compose.ui.geometry.Size(w*.008f,h*.038f))}
                    }
                }
                "forest"->listOf(.067f,.145f,.258f,.797f,.90f,.97f).forEachIndexed{i,x->
                    val top=h*(.51f+(i%3)*.07f)
                    val tree=androidx.compose.ui.graphics.Path().apply{moveTo(w*x,top);lineTo(w*x-w*.055f,h*.8f);lineTo(w*x-w*.023f,h*.8f);lineTo(w*x-w*.07f,h*.96f);lineTo(w*x+w*.07f,h*.96f);lineTo(w*x+w*.023f,h*.8f);lineTo(w*x+w*.055f,h*.8f);close()}
                    drawPath(tree,scene[4])
                }
            }
        }
    }
    }
}
