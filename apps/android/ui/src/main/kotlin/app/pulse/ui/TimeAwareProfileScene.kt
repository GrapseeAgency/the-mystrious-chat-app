package app.pulse.ui

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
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
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.res.imageResource
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.contentDescription
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner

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
    val context = LocalContext.current
    var phaseOfDay by remember { mutableStateOf(ProfileDayPhase.forHour(java.time.LocalTime.now().hour)) }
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
            val now = java.time.ZonedDateTime.now()
            phaseOfDay = ProfileDayPhase.forHour(now.hour)
            kotlinx.coroutines.delay(ProfileDayPhase.millisUntilNext(now))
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
    val scene = when (phaseOfDay) {
        ProfileDayPhase.Morning -> listOf(Color(0xFF688A9E), Color(0xFFF5C58A), Color(0xFF577868), Color(0xFF294C49), Color(0xFFFFF1BA))
        ProfileDayPhase.Daylight -> listOf(Color(0xFF5593BF), Color(0xFFC6E2DC), Color(0xFF729C89), Color(0xFF416C60), Color(0xFFFFF8D4))
        ProfileDayPhase.Dusk -> listOf(Color(0xFF594E79), Color(0xFFED9D68), Color(0xFF825965), Color(0xFF393D52), Color(0xFFFFDDAA))
        ProfileDayPhase.Night -> listOf(Color(0xFF101B36), Color(0xFF344765), Color(0xFF34465A), Color(0xFF192C3E), Color(0xFFE8ECDC))
    }
    val night = phaseOfDay == ProfileDayPhase.Night
    val tone = remember(phaseOfDay) { ColorFilter.tint(scene[4]) }
    val panning = interactive && animate && theme != "classic"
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
        if (panning) {
            scaleX = 1.10f
            translationX = size.width * pan
        }
    }) {
        val phase = if (animate) frameSeconds else 0.0
        val opening = if (animate) profileOpeningLift(openingAge) * (if (gentle) .45f else 1f) else 0f
        drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(scene.take(2)))
        val tint = when (atmosphere) {
            "mist" -> Color(0xFFB9D5E3).copy(alpha = .33f)
            "honey" -> Color(0xFFEFB66B).copy(alpha = .25f)
            "moonlit" -> Color(0xFF645A9E).copy(alpha = .36f)
            else -> Color.Transparent
        }
        if (tint != Color.Transparent) drawRect(androidx.compose.ui.graphics.Brush.verticalGradient(listOf(tint, Color.Transparent)))
        val w = size.width
        val h = size.height
        val scale = minOf(w / 360f, h / 132f)
        val center = when (phaseOfDay) {
            ProfileDayPhase.Morning -> Offset(w * .306f, h * .447f)
            ProfileDayPhase.Daylight -> Offset(w * .5f, h * .182f)
            ProfileDayPhase.Dusk -> Offset(w * .667f, h * .568f)
            ProfileDayPhase.Night -> Offset(w * .675f + scale * 3f * kotlin.math.sin(phase * .38).toFloat(),
                h * .235f + scale * 2f * kotlin.math.sin(phase * .59).toFloat())
        }
        if (cirrus != null) drawProfileHalo(center, scale, scene[4], night, opening)
        if (night) {
            listOf(.067f to .14f, .15f to .30f, .24f to .11f, .35f to .25f, .43f to .10f, .52f to .36f, .77f to .15f, .87f to .32f, .94f to .09f).forEachIndexed { index, (x, y) ->
                val alpha = if (!animate) .78f else .63f + .23f * kotlin.math.sin(phase * 1.20 + index * 1.61).toFloat()
                drawCircle(scene[4].copy(alpha = alpha), 1.15f * scale, Offset(x * w, y * h))
            }
            val moon = androidx.compose.ui.graphics.Path().apply {
                moveTo(center.x + 8f * scale, center.y - 17f * scale)
                cubicTo(center.x - 15f * scale, center.y - 20f * scale, center.x - 23f * scale, center.y + 20f * scale, center.x + 17f * scale, center.y + 11f * scale)
                cubicTo(center.x + 1f * scale, center.y + 10f * scale, center.x - 1f * scale, center.y - 7f * scale, center.x + 8f * scale, center.y - 17f * scale)
                close()
            }
            drawPath(moon, scene[4])
        } else {
            drawCircle(scene[4], 17f * scale, center)
            val birds = androidx.compose.ui.graphics.Path().apply {
                listOf(.106f to .26f, .272f to .364f).forEachIndexed { i, (x, y) ->
                    val drift = if (!animate) 0f else .031f * kotlin.math.sin(phase * .52 + i * .8).toFloat()
                    val lift = if (!animate) 0f else .015f * kotlin.math.sin(phase * .77 + i).toFloat()
                    val wing = .056f + (if (!animate) 0f else .016f * kotlin.math.sin(phase * 3.2 + i).toFloat())
                    val cx = w * (x + drift)
                    val cy = h * (y + lift)
                    moveTo(cx - .055f * w, cy)
                    quadraticBezierTo(cx - .028f * w, cy - wing * h, cx, cy)
                    quadraticBezierTo(cx + .028f * w, cy - wing * h, cx + .055f * w, cy)
                }
            }
            drawPath(birds, scene[3].copy(alpha=.7f), style=androidx.compose.ui.graphics.drawscope.Stroke(width=1.4f*scale, cap=androidx.compose.ui.graphics.StrokeCap.Round))
        }
        // Painter order: sky and halo, celestial body, translucent cloud, opaque landscape.
        if (cirrus != null) drawProfileCirrus(cirrus, tone, night, phase, opening)
        val hills = androidx.compose.ui.graphics.Path().apply {
            moveTo(0f,h*.795f); quadraticBezierTo(w*.13f,h*.50f,w*.283f,h*.697f)
            quadraticBezierTo(w*.43f,h*.88f,w*.583f,h*.659f)
            quadraticBezierTo(w*.78f,h*.49f,w,h*.674f)
            lineTo(w,h); lineTo(0f,h); close()
        }
        drawPath(hills,scene[2])
        val land = androidx.compose.ui.graphics.Path().apply {
            moveTo(0f,h*.879f); quadraticBezierTo(w*.18f,h*.67f,w*.347f,h*.833f)
            quadraticBezierTo(w*.51f,h*.98f,w*.678f,h*.795f)
            quadraticBezierTo(w*.84f,h*.65f,w,h*.818f)
            lineTo(w,h); lineTo(0f,h); close()
        }
        drawPath(land,scene[3])
        when(theme){
            "ocean"->{
                drawRect(scene[2],topLeft=Offset(0f,h*.63f),size=androidx.compose.ui.geometry.Size(w,h*.37f))
                repeat(5){i->
                    val y=h*(.68f+i*.07f)
                    val wave=androidx.compose.ui.graphics.Path().apply{moveTo(0f,y);repeat(4){j->quadraticBezierTo(w*(j+.5f)/4,y-h*.04f,w*(j+1)/4,y)}}
                    drawPath(wave,if(i%2==0)scene[4].copy(alpha=.55f) else scene[3],style=androidx.compose.ui.graphics.drawscope.Stroke(width=2f*scale))
                }
            }
            "city"->{
                val heights=listOf(32,55,42,72,48,64,35,56,42,68,37,48)
                drawRect(scene[3],topLeft=Offset(0f,h*.8f),size=androidx.compose.ui.geometry.Size(w,h*.2f))
                heights.forEachIndexed{i,v->
                    val bh=v*h/132f;val left=w*(i+.08f)/12;val top=h*.833f-bh
                    drawRect(scene[if(i%2==0)2 else 3],Offset(left,top),androidx.compose.ui.geometry.Size(w*.069f,bh))
                    repeat(v/12){j->drawRect(scene[4].copy(alpha=.65f),Offset(left+w*.018f,top+h*(.045f+j*.09f)),androidx.compose.ui.geometry.Size(w*.008f,h*.038f))}
                }
            }
            "forest"->listOf(.067f,.145f,.258f,.797f,.90f,.97f).forEachIndexed{i,x->
                val top=h*(.51f+(i%3)*.07f)
                val tree=androidx.compose.ui.graphics.Path().apply{moveTo(w*x,top);lineTo(w*x-w*.055f,h*.8f);lineTo(w*x-w*.023f,h*.8f);lineTo(w*x-w*.07f,h*.96f);lineTo(w*x+w*.07f,h*.96f);lineTo(w*x+w*.023f,h*.8f);lineTo(w*x+w*.055f,h*.8f);close()}
                drawPath(tree,scene[3])
            }
        }
    }
    }
}
