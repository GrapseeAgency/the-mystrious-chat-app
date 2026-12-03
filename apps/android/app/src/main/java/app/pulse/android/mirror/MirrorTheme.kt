package app.pulse.android.mirror

import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import kotlin.math.abs

/**
 * R73 - the mirror motion tokens. The web drives every interaction through
 * src/lib/motion.ts spring presets; the mirror carries the SAME numbers so
 * press states, sheet entrances and dock motion feel identical.
 */
internal object MirrorMotion {
    /** web pressSpring (motion.ts) - the whileTap response. */
    fun <T> press(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioMediumBouncy,
        stiffness = Spring.StiffnessMediumLow,
    )

    /** web spring.snappy (500/34) - entrances that must feel immediate. */
    fun <T> snappy(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioLowBouncy,
        stiffness = Spring.StiffnessMediumLow,
    )

    /** web spring.soft (300/28) - larger surfaces, room/sheet slides. */
    fun <T> soft(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioMediumBouncy,
        stiffness = Spring.StiffnessLow,
    )

    /** web pressTap scale (motion.ts pressTap { scale: 0.94 }). */
    const val PRESS_SCALE = 0.94f
}

/**
 * R73 - web whileTap press physics, drop-in for `.clickable {}`: the surface
 * squashes to the pressTap scale with the pressSpring spring and springs back
 * on release (motion.ts pressTap). Fires the web press haptic (8ms pattern)
 * on press-down. Ripple-free like the web (indication = null).
 */
internal fun Modifier.mirrorPressClick(
    onClick: () -> Unit,
    enabled: Boolean = true,
    scaleDown: Float = MirrorMotion.PRESS_SCALE,
): Modifier = composed {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(
        targetValue = if (pressed) scaleDown else 1f,
        animationSpec = MirrorMotion.press(),
        label = "mirrorPress",
    )
    val haptics = LocalHapticFeedback.current
    androidx.compose.runtime.LaunchedEffect(pressed) {
        if (pressed) haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
    }
    this
        .graphicsLayer {
            scaleX = scale
            scaleY = scale
        }
        .clickable(
            interactionSource = interaction,
            indication = null,
            enabled = enabled,
            onClick = onClick,
        )
}

/**
 * R59 - the artboard palette, lifted verbatim from the web's globals.css
 * (R54 ARTBOARD EMBER block) plus the avatar gradient pairs from
 * pulse-utils.ts. The mirror shares the EXACT numbers the browser renders.
 */
internal object MirrorArt {

    // globals.css art tokens
    val Bg = Color(0xFF0D0906)
    val Text = Color(0xFFF5EFE8)
    val TextSoft = Color(0xFFCBC0B4)
    val Dim = Color(0xFF9B8C7B)
    val Faint = Color(0xFF7A6D5D)
    val Hairline = Color(0x14FFFFFF) // rgba(255,255,255,0.08)
    val Chip = Color(0x0FFFFFFF) // rgba(255,255,255,0.06)
    val ChipActive = Color(0x29FFFFFF) // rgba(255,255,255,0.16)
    val White10 = Color(0x1AFFFFFF) // white/10 - the idle chip count bubble
    val White20 = Color(0x33FFFFFF) // white/20 - active folder count bubble
    val White7 = Color(0x12FFFFFF) // white/[0.07] - folder idle count, search pill
    val Panel = Color(0xA818120D) // rgba(24,18,13,0.66)
    val BubbleOut = Color(0xFFF2EBDF) // --art-bubble-out bone cream
    val OnBubbleOut = Color(0xFF20150C) // --art-ink
    val Ink = Color(0xFF20150C) // --art-ink (alias used by room metas/quotes)
    val InkSoft = Color(0xA820150C) // --art-ink-soft rgba(32,21,12,.66)
    val InkFaint = Color(0x7A20150C) // --art-ink-faint rgba(32,21,12,.48)
    val BubbleIn = Color(0xFF291F16) // --art-bubble-in rgba(41,31,22,.94)
    val Accent = Color(0xFFFF7A3D)
    val Accent2 = Color(0xFFFFB86B)
    val Red = Color(0xFFFF453A)
    val SceneTop = Color(0xFF2B1C10)
    val PresenceOnline = Color(0xFF10B981) // emerald-500 (web presence truth)
    val PresenceOffline = Color(0xFF52525B) // zinc-600 dot truth
    val PresenceRing = Color(0xFF18181B) // zinc-900 - the dark ring around the dot
    val SealAmber = Color(0xFFC9762B)

    // FAB / ember gradient (art-fab)
    val FabGradient = Brush.linearGradient(listOf(Color(0xFFF0A35C), Accent, Color(0xFFD95F22)))

    // Dock badge gradient (rose-500 -> red-500)
    val BadgeGradient = Brush.linearGradient(listOf(Color(0xFFF43F5E), Color(0xFFEF4444)))

    /** avatar gradient 400 -> 600 pairs (pulse-utils AVATAR_GRADIENTS). */
    fun avatarGradient(color: String?, isGroup: Boolean = false, id: String = ""): List<Color> {
        if (isGroup) return groupGradient(id)
        return when (color) {
            "rose" -> listOf(Color(0xFFFB7185), Color(0xFFE11D48))
            "amber" -> listOf(Color(0xFFFBBF24), Color(0xFFD97706))
            "violet" -> listOf(Color(0xFFA78BFA), Color(0xFF7C3AED))
            "teal" -> listOf(Color(0xFF2DD4BF), Color(0xFF0D9488))
            "orange" -> listOf(Color(0xFFFB923C), Color(0xFFEA580C))
            "pink" -> listOf(Color(0xFFF472B6), Color(0xFFDB2777))
            "cyan" -> listOf(Color(0xFF22D3EE), Color(0xFF0891B2))
            else -> listOf(Color(0xFF34D399), Color(0xFF059669)) // emerald
        }
    }

    private val GROUP_GRADIENTS = listOf(
        Color(0xFFA78BFA) to Color(0xFF9333EA), // violet-400 -> purple-600
        Color(0xFFE879F9) to Color(0xFF9333EA), // fuchsia-400 -> purple-600
        Color(0xFFC084FC) to Color(0xFF6D28D9), // purple-400 -> violet-700
        Color(0xFFD946EF) to Color(0xFF6D28D9), // fuchsia-500 -> violet-700
    )

    fun groupGradient(id: String): List<Color> {
        val pair = GROUP_GRADIENTS[abs(hashString(id)) % GROUP_GRADIENTS.size]
        return listOf(pair.first, pair.second)
    }

    fun avatarBrush(color: String?, isGroup: Boolean = false, id: String = ""): Brush =
        Brush.verticalGradient(avatarGradient(color, isGroup, id))

    fun hashString(value: String): Int {
        var h = 0
        for (ch in value) h = (h * 31 + ch.code) or 0
        return abs(h)
    }

    /** initialsOf - first letters of the first two words, uppercase. */
    fun initials(name: String): String {
        val parts = name.trim().split(Regex("\\s+")).filter { it.isNotBlank() }
        if (parts.isEmpty()) return "?"
        if (parts.size == 1) return parts[0].take(2).uppercase()
        return (parts[0].first() + "" + parts[parts.size - 1].first()).uppercase()
    }
}

// Native botanical scenes. Cache geometry per size; no timer, asset download,
// input handling or motion. The original Autumn modifier is used verbatim.
internal fun botanicalSurface(theme: app.pulse.ui.PulseUiTheme, autumn: Modifier): Modifier {
    val cherry = theme == app.pulse.ui.PulseUiTheme.SAKURA
    if (!cherry && theme != app.pulse.ui.PulseUiTheme.BIRCH) return autumn
    return Modifier.drawWithCache {
        val w = size.width
        val h = size.height
        val u = minOf(w, h)
        val base = Brush.verticalGradient(
            listOf(theme.pageBaseDarkTop ?: theme.pageBaseDark, theme.pageBaseDark),
            endY = h.coerceAtLeast(1f),
        )
        val accent = theme.accentDark
        val mist = Brush.radialGradient(
            listOf(accent.copy(alpha = .13f), Color.Transparent),
            center = Offset(w * .25f, h * .08f),
            radius = (maxOf(w, h) * .57f).coerceAtLeast(1f),
        )
        val trunks = Path()
        val details = Path()
        if (cherry) {
            trunks.moveTo(w, 0f)
            trunks.cubicTo(w*.86f,h*.10f,w*.79f,h*.12f,w*.66f,h*.20f)
            trunks.cubicTo(w*.54f,h*.28f,w*.33f,h*.22f,w*.23f,h*.29f)
            trunks.moveTo(w*.81f,h*.12f)
            trunks.cubicTo(w*.69f,h*.12f,w*.56f,h*.09f,w*.52f,h*.04f)
            trunks.moveTo(w*.66f,h*.20f)
            trunks.quadraticBezierTo(w*.59f,h*.25f,w*.58f,h*.35f)
            val sprays = listOf(.52f to .058f,.62f to .115f,.73f to .14f,.65f to .198f,
                .50f to .235f,.38f to .25f,.25f to .288f,.59f to .32f,.89f to .09f)
            for ((x,y) in sprays) {
                for (i in 0 until 5) {
                    val angle = i * 1.256637f
                    val dx = kotlin.math.cos(angle) * u * .011f
                    val dy = kotlin.math.sin(angle) * u * .011f
                    val r = u * .009f
                    details.addOval(androidx.compose.ui.geometry.Rect(
                        x*w+dx-r,y*h+dy-r,x*w+dx+r,y*h+dy+r,
                    ))
                }
            }
        } else {
            for ((index, x) in listOf(.036f,.11f,.22f,.80f,.91f,.978f).withIndex()) {
                val bend = if (index % 2 == 0) .04f else -.03f
                trunks.moveTo(w*x-u*.012f,h)
                trunks.quadraticBezierTo(w*(x+bend),h*.52f,w*(x+bend*.5f),0f)
                trunks.lineTo(w*(x+bend*.5f)+u*.011f,0f)
                trunks.quadraticBezierTo(w*(x+bend)+u*.01f,h*.52f,w*x+u*.016f,h)
                trunks.close()
                for (step in 1..9) {
                    val t=step/10f
                    val cx=w*(x+bend*(1f-t)*(.5f+1.5f*t))
                    val cy=h*t+u*.04f*(index%3)
                    details.moveTo(cx-u*.004f,cy)
                    details.lineTo(cx+u*(.006f+.003f*(step%3)),cy+u*.003f)
                }
            }
        }
        onDrawBehind {
            drawRect(base)
            drawRect(mist)
            if (cherry) drawPath(trunks, accent.copy(alpha=.16f), style=Stroke(width=u*.006f))
            else drawPath(trunks, accent.copy(alpha=.085f))
            if (cherry) drawPath(details, accent.copy(alpha=.16f))
            else drawPath(details, theme.pageBaseDark.copy(alpha=.56f), style=Stroke(width=u*.003f))
        }
    }
}
