package app.pulse.android.mirror

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.colorspace.ColorSpaces
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import app.pulse.android.R
import kotlin.math.PI
import kotlin.math.sin

private val pixelBioFont = FontFamily(Font(R.font.pixelify_sans))
private val calligraphyBioFont = FontFamily(Font(R.font.dancing_script))

private data class BioInkColors(val edge: Color, val reflection: Color)

/** Tint the chosen foreground rather than painting an opaque white stripe over it. */
private fun bioInkColors(foreground: Color, accent: Color): BioInkColors {
    if (foreground == Color.Unspecified || accent == Color.Unspecified) return BioInkColors(foreground, foreground)
    val linear = ColorSpaces.LinearSrgb
    val base = foreground.convert(linear)
    val tint = accent.convert(linear)
    fun tone(color: Color) = .2126f * color.red + .7152f * color.green + .0722f * color.blue
    val darkInk = tone(base) < .42f
    val towardMid = if (darkInk) tone(tint) - tone(base) else tone(base) - tone(tint)
    val amount = if (towardMid > 0f) minOf(.34f, .052f / towardMid) else .34f
    fun mix(r: Float, g: Float, b: Float, t: Float) = Color(
        red = (base.red + (r - base.red) * t).coerceIn(0f, 1f),
        green = (base.green + (g - base.green) * t).coerceIn(0f, 1f),
        blue = (base.blue + (b - base.blue) * t).coerceIn(0f, 1f),
        alpha = base.alpha, colorSpace = linear,
    )
    val clearSide = if (darkInk) 0f else 1f
    return BioInkColors(mix(tint.red, tint.green, tint.blue, amount),
        mix(clearSide, clearSide, clearSide, .17f))
}

/** Applies the server-projected style to the actual authorized bio text. */
@OptIn(androidx.compose.ui.text.ExperimentalTextApi::class)
@Composable
internal fun ProfileBioText(text: String, style: String?, foreground: Color, accent: Color,
    modifier: Modifier = Modifier, size: TextUnit = 14.sp, lineHeight: TextUnit = 19.sp,
    align: TextAlign? = null, typeface: String? = null, useGradient: Boolean? = null,
    animate: Boolean? = null) {
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val highContrast = app.pulse.ui.LocalPulseHighContrast.current
    val gradient = (useGradient ?: (style == "gradient")) && !highContrast
    val motion = (animate ?: (style == "gradient")) && !highContrast &&
        phase.isAtLeast(Lifecycle.State.RESUMED) && !app.pulse.ui.LocalPulseReducedMotion.current &&
        !app.pulse.ui.PulseMotionGate.quiet
    val duration=if(app.pulse.ui.LocalPulseGentleMotion.current)640 else 920
    val focus = remember { Animatable(.5f) }
    var swept by remember(text, style, typeface, useGradient, animate) { mutableStateOf(false) }
    var sweeping by remember(text, style, typeface, useGradient, animate) { mutableStateOf(false) }
    LaunchedEffect(text,style,typeface,useGradient,animate,motion,duration) {
        if (!motion || swept) { sweeping = false; return@LaunchedEffect }
        swept = true
        focus.snapTo(.19f)
        sweeping = true
        try { focus.animateTo(.81f,tween(duration)) } finally { sweeping = false }
    }
    // Leave the entire string to the platform shaper and font fallback chain.
    val font = when (typeface) {
        "modern", "minimal" -> FontFamily.SansSerif
        "pixel" -> pixelBioFont
        "calligraphy" -> calligraphyBioFont
        else -> when (style) {
            "serif" -> FontFamily.Serif
            "mono" -> FontFamily.Monospace
            else -> FontFamily.Default
        }
    }
    val weight = if (typeface == "minimal" && !highContrast) FontWeight.Light else FontWeight.Normal
    if (gradient) {
        val middle = if (sweeping && motion) focus.value else .5f
        val ink = remember(foreground, accent) { bioInkColors(foreground, accent) }
        val hue = Brush.horizontalGradient(0f to ink.edge, (middle - .14f) to foreground,
            middle to ink.reflection, (middle + .14f) to foreground, 1f to ink.edge)
        Text(text, modifier, style = TextStyle(brush = hue, fontFamily = font, fontWeight = weight,
            fontSize = size, lineHeight = lineHeight, textAlign = align ?: TextAlign.Unspecified))
    } else {
        val animatedModifier = if (sweeping && motion) {
            modifier.graphicsLayer {
                val progress = ((focus.value - .19f) / .62f).coerceIn(0f, 1f)
                translationY = -(1.5.dp.toPx()) * sin(progress * PI).toFloat()
            }
        } else modifier
        Text(text, animatedModifier, color = foreground, fontFamily = font, fontWeight = weight,
            fontSize = size, lineHeight = lineHeight, textAlign = align)
    }
}
