package app.pulse.ui

import android.os.Build
import android.util.DisplayMetrics
import android.view.Display
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.TextUnitType
import androidx.compose.ui.unit.dp

/**
 * An authored dp value describes ink at the device's normal display size.
 * Convert just that ink to live layout dp. This never replaces Compose density:
 * Android insets, controls' hit bounds, body text and editable text remain native.
 */
fun pulseOpticalChromeDp(authored: Float, activeDensity: Float, stableDensity: Float): Dp {
    val a = if (activeDensity.isFinite() && activeDensity > 0f) activeDensity else 1f
    val s = if (stableDensity.isFinite() && stableDensity > 0f) stableDensity else a
    return (authored * s / a).dp
}

/** The platform stable density describes the built-in default display, not another display. */
@Composable
private fun pulseStablePhoneDensity(active: Density): Float {
    val display = LocalView.current.display?.displayId
    val d = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N &&
        display == Display.DEFAULT_DISPLAY
    ) DisplayMetrics.DENSITY_DEVICE_STABLE.toFloat() / DisplayMetrics.DENSITY_DEFAULT
    else active.density
    return if (d.isFinite() && d > 0f) d else active.density
}

@Composable
fun pulseAuthoredChromeDp(authored: Float): Dp {
    val active = LocalDensity.current
    return pulseOpticalChromeDp(authored, active.density, pulseStablePhoneDensity(active))
}

/** dp→sp uses the system font converter, including non-linear font scaling. */
@Composable
fun pulseAuthoredChromeSp(authored: Float): TextUnit {
    val active = LocalDensity.current
    val optical = pulseOpticalChromeDp(authored, active.density, pulseStablePhoneDensity(active))
    return with(active) { optical.toSp() }
}

@Composable
fun pulseAuthoredChromeStyle(style: TextStyle): TextStyle {
    val active = LocalDensity.current
    val stable = pulseStablePhoneDensity(active)
    fun pin(value: TextUnit): TextUnit = if (value.type == TextUnitType.Sp) {
        with(active) { pulseOpticalChromeDp(value.value, active.density, stable).toSp() }
    } else value
    return style.copy(
        fontSize = pin(style.fontSize),
        lineHeight = pin(style.lineHeight),
        letterSpacing = pin(style.letterSpacing),
    )
}
