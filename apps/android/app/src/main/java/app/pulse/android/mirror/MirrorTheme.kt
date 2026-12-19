package app.pulse.android.mirror

import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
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

/** Native interaction tokens: one settle, no decorative overshoot. */
internal object MirrorMotion {
    /** web pressSpring (motion.ts) - the whileTap response. */
    fun <T> press(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = Spring.StiffnessMedium,
    )

    /** web spring.snappy (500/34) - entrances that must feel immediate. */
    fun <T> snappy(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = Spring.StiffnessMediumLow,
    )

    /** web spring.soft (300/28) - larger surfaces, room/sheet slides. */
    fun <T> soft(): androidx.compose.animation.core.SpringSpec<T> = spring(
        dampingRatio = Spring.DampingRatioNoBouncy,
        stiffness = Spring.StiffnessLow,
    )

    /** web pressTap scale (motion.ts pressTap { scale: 0.94 }). */
    const val PRESS_SCALE = 0.98f
}

/**
 * Native press feedback. Reduced motion keeps the button available without scale.
 */
internal fun Modifier.mirrorPressClick(
    onClick: () -> Unit,
    enabled: Boolean = true,
    scaleDown: Float = MirrorMotion.PRESS_SCALE,
): Modifier = composed {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val reduceMotion = app.pulse.ui.LocalPulseReducedMotion.current
    val scale by animateFloatAsState(
        targetValue = if (pressed && !reduceMotion) scaleDown else 1f,
        animationSpec = if (reduceMotion) androidx.compose.animation.core.snap() else MirrorMotion.press(),
        label = "mirrorPress",
    )
    val haptics = LocalHapticFeedback.current
    androidx.compose.runtime.LaunchedEffect(pressed) {
        if (pressed && enabled) haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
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
 * A warm neutral role scale; identity, destructive states, and user art are
 * independent. Outgoing warmth stays distinct without lighting up the canvas.
 */
internal object MirrorArt {

    // globals.css art tokens
    val Bg = Color(0xFF181619)
    val Text = Color(0xFFF6F0ED)
    val TextSoft = Color(0xFFD7C8C4)
    val Dim = Color(0xFFBFAFAA)
    val Faint = Color(0xFFC9B8B3)
    val Hairline = Color(0x14FFFFFF) // rgba(255,255,255,0.08)
    val Chip = Color(0x0FFFFFFF) // rgba(255,255,255,0.06)
    val ChipActive = Color(0x29FFFFFF) // rgba(255,255,255,0.16)
    val White10 = Color(0x1AFFFFFF) // white/10 - the idle chip count bubble
    val White20 = Color(0x33FFFFFF) // white/20 - active folder count bubble
    val White7 = Color(0x12FFFFFF) // white/[0.07] - folder idle count, search pill
    val Panel = Color(0xFF282226) // rgba(24,18,13,0.66)
    val BubbleOut = Color(0xFF543B37)
    val BubbleOutLow = Color(0xFF46312F)
    val BubbleIn = Color(0xFF342A2B)
    val Accent = Color(0xFFF1AD95)
    val Accent2 = Color(0xFFF5BDA9)
    val Red = Color(0xFFFF453A)
    val SceneTop = Color(0xFF31272B)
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
        if (color?.startsWith("#") == true && app.pulse.ui.PulsePalette.parse(color) != null) {
            return app.pulse.ui.PulsePalette.gradientFor("", color)
        }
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

    /** The profile preview, ordinary room and Mirror chrome display the identical monogram. */
    fun initials(name: String): String = app.pulse.ui.initialsOf(name)
}

/** Keep Mirror call sites source-compatible; assets and painting belong to the shared UI module. */
internal fun botanicalAppearance(theme: app.pulse.ui.PulseUiTheme) = app.pulse.ui.pulseSeasonArt(theme)

@Composable
internal fun botanicalSurface(theme: app.pulse.ui.PulseUiTheme, autumn: Modifier,
                             dark: Boolean = true, preview: Boolean = false): Modifier =
    when {
        !dark -> autumn
        app.pulse.ui.LocalPulseHighContrast.current ->
            Modifier.background(theme.pageBase(dark = true))
        theme == app.pulse.ui.PulseUiTheme.GLASS -> Modifier.referenceScene(ReferenceScene.Shell)
        else -> Modifier.mirrorGround(theme.pageBaseDarkTop ?: theme.pageBaseDark, theme.pageBaseDark)
    }

/** Colors sampled from the selected app theme, not from a room wallpaper.
 * The legacy palette is the fallback so a theme switch never rewrites room preferences. */
internal object BotanicalChrome {
    private fun pick(theme: app.pulse.ui.PulseUiTheme, autumn: Color, cherry: Long, birch: Long): Color =
        when (theme) {
            app.pulse.ui.PulseUiTheme.SAKURA -> Color(cherry)
            app.pulse.ui.PulseUiTheme.BIRCH -> Color(birch)
            app.pulse.ui.PulseUiTheme.WINTER -> snowChrome(Color(birch))
            else -> autumn
        }

    // Existing controls supply an explicit cool neutral sample per role. Carry
    // that role's brightness and alpha into the blue-slate winter ramp; never
    // remap user media, status colors, identity colors or destructive actions.
    private fun snowChrome(sample: Color): Color {
        val tone = .213f * sample.red + .715f * sample.green + .072f * sample.blue
        val shoulder = 4f * tone * (1f - tone)
        return Color((tone - .17f * shoulder).coerceIn(0f, 1f), (tone + .007f * shoulder).coerceIn(0f, 1f),
            (tone + .105f * shoulder).coerceIn(0f, 1f), sample.alpha)
    }

    val accent: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Accent2, 0xFFF2AAC8, 0xFFB7D6C6)
    val text: Color
        @Composable get() = if(app.pulse.ui.LocalPulseHighContrast.current)Color.White else pick(app.pulse.ui.LocalPulseUiTheme.current,MirrorArt.Text,0xFFF8EFF6,0xFFECF5F1)
    val muted: Color
        @Composable get() = if(app.pulse.ui.LocalPulseHighContrast.current)Color(0xFFF2ECE7) else pick(app.pulse.ui.LocalPulseUiTheme.current,MirrorArt.Dim,0xFFB9A7B6,0xFFA1B7B2)
    val panel: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Panel, 0xDC211824, 0xDC172425)
            .let{if(app.pulse.ui.LocalPulseHighContrast.current)it.copy(alpha=1f) else it}
    val roomHeader: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, Color(0xF2251F24), 0xD9211824, 0xD9172425)
    val incoming: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleIn, 0xFF322438, 0xFF243535)
    val outgoing: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleOut, 0xFF543E55, 0xFF36544C)
    val outgoingLow: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleOutLow, 0xFF473346, 0xFF2E4640)
    val outgoingInk: Color
        @Composable get() = if (app.pulse.ui.LocalPulseHighContrast.current) Color.White else Color(0xFFFBF2EC)
    val outgoingQuiet: Color
        @Composable get() = if (app.pulse.ui.LocalPulseHighContrast.current) Color.White else Color(0xFFD7C2BD)
    val faint: Color
        @Composable get() = control(MirrorArt.Faint, 0xFFAA96A6, 0xFF8DA8A1)
    val sheet: Color
        @Composable get() = control(Color(0xFF30282E), 0xF2211824, 0xF2172425)
    val field: Color
        @Composable get() = if(app.pulse.ui.LocalPulseHighContrast.current)control(Color(0xFF342D34),0xFF36293B,0xFF2B3B3C)
            else control(MirrorArt.White7,0xF236293B,0xF22B3B3C)
    val border: Color
        @Composable get() = if(app.pulse.ui.LocalPulseHighContrast.current)Color(0xFF9F968D) else control(MirrorArt.Hairline,0x3EC9A6BF,0x43AAC8BE)

    @Composable
    fun control(autumn: Color, cherry: Long, birch: Long): Color =
        pick(app.pulse.ui.LocalPulseUiTheme.current, autumn, cherry, birch)

    /** Only remap known decorative roles, never arbitrary photos, system status
     * colors or message/attachment colors supplied by callers. */
    @Composable
    fun glyph(tint: Color): Color = when (tint) {
        MirrorArt.Text -> text
        MirrorArt.TextSoft -> control(tint, 0xFFE5D9E5, 0xFFD1E1DB)
        MirrorArt.Dim -> muted
        MirrorArt.Faint -> faint
        MirrorArt.Accent, MirrorArt.Accent2 -> control(tint, 0xFFF2AAC8, 0xFFB7D6C6)
        else -> tint
    }

    // App-owned composer chrome. On-media overlays intentionally keep
    // their independent black/white contrast and never use these colors.
    val composerField: Color
        @Composable get() = when (app.pulse.ui.LocalPulseUiTheme.current) {
            app.pulse.ui.PulseUiTheme.GLASS -> Color(0xFF3C3239)
            else -> this.field
        }
    val composerFocus: Color
        @Composable get() = control(Color(0xA1F5BDA9), 0x89F2AAC8, 0x89B7D6C6)
    val composerRim: Color
        @Composable get() = when (app.pulse.ui.LocalPulseUiTheme.current) {
            app.pulse.ui.PulseUiTheme.GLASS -> Color(0x3AACA0A6)
            else -> border
        }
    val selectionLow: Color
        @Composable get() = control(Color(0x22F5BDA9), 0x2CF2AAC8, 0x2CB7D6C6)
    val selectionRing: Color
        @Composable get() = control(Color(0xA1F5BDA9), 0x73F2AAC8, 0x73B7D6C6)

    /** Elevated group and quiet icon shelves share one neutral, without a rim per item. */
    val groupSurface: Color
        @Composable get() = if (app.pulse.ui.LocalPulseHighContrast.current) this.field
            else control(Color(0xFF292329), 0xFF322736, 0xFF263235)

    val pressedSurface: Color
        @Composable get() = control(Color(0xFF372E34), 0xFF433245, 0xFF344244)

    val selectedInk: Color
        @Composable get() = app.pulse.ui.pulseInkOnAccent(accent)

    val fab: Brush
        @Composable get() {
            val theme = app.pulse.ui.LocalPulseUiTheme.current
            return Brush.linearGradient(
                when (theme) {
                    app.pulse.ui.PulseUiTheme.SAKURA -> listOf(Color(0xFFA74877), Color(0xFF773660))
                    app.pulse.ui.PulseUiTheme.BIRCH -> listOf(Color(0xFF4B7668), Color(0xFF35576A))
                    app.pulse.ui.PulseUiTheme.WINTER -> listOf(Color(0xFF426C89), Color(0xFF344B67))
                    else -> listOf(Color(0xFFF5C4B0), Color(0xFFE5A990))
                },
            )
        }
}


/** Shared chrome for settings around a profile's own photos, aura, and audio. */
@Composable
internal fun Modifier.profileSeasonalPanel(): Modifier {
    val shape = RoundedCornerShape(18.dp)
    return clip(shape).background(BotanicalChrome.groupSurface)
        .then(if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier)
}
