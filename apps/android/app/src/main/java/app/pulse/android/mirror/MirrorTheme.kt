package app.pulse.android.mirror

import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.res.imageResource
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import app.pulse.android.R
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
    val reduceMotion = app.pulse.ui.LocalPulseReducedMotion.current
    val scale by animateFloatAsState(
        targetValue = if (pressed && !reduceMotion) scaleDown else 1f,
        animationSpec = if (reduceMotion) androidx.compose.animation.core.snap() else MirrorMotion.press(),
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
    val Faint = Color(0xFFAA9684)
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

    /** initialsOf - first letters of the first two words, uppercase. */
    fun initials(name: String): String {
        val parts = name.trim().split(Regex("\\s+")).filter { it.isNotBlank() }
        if (parts.isEmpty()) return "?"
        if (parts.size == 1) return parts[0].take(2).uppercase()
        return (parts[0].first() + "" + parts[parts.size - 1].first()).uppercase()
    }
}

/** Physical placement, not layout direction: the original light always falls from one side.
 * The signed pivot may lie beyond the viewport; only the visible edge is published as artwork. */
internal data class SeasonMount(
    val width: Float, val anchorX: Float, val anchorY: Float, val pivotX: Float, val pivotY: Float,
    val flipX: Boolean = false, val flipY: Boolean = false,
)
internal data class BotanicalAppearance(
    val title: String, val drawable: Int, val material: Int, val canopy: SeasonMount, val detail: SeasonMount,
    val canopyAlpha: Float, val detailAlpha: Float, val preserveAutumnGround: Boolean = false,
)

internal fun botanicalAppearance(theme: app.pulse.ui.PulseUiTheme): BotanicalAppearance? = when (theme) {
    app.pulse.ui.PulseUiTheme.GLASS -> BotanicalAppearance("Autumn", R.drawable.maple_canopy, R.drawable.maple_keys,
        SeasonMount(.82f, 1f, 0f, .84f, .22f, flipX = true, flipY = true), SeasonMount(.55f, 0f, .72f, .32f, .50f), .29f, .22f, true)
    app.pulse.ui.PulseUiTheme.SAKURA -> BotanicalAppearance("Cherry Blossom", R.drawable.yoshino_canopy, R.drawable.yoshino_water,
        SeasonMount(.85f, 0f, 0f, .22f, .24f, flipY = true), SeasonMount(.69f, 1f, .58f, .56f, .45f), .29f, .19f)
    app.pulse.ui.PulseUiTheme.BIRCH -> BotanicalAppearance("Silver Birch", R.drawable.birch_canopy, R.drawable.birch_paper,
        SeasonMount(.73f, 1f, 0f, .53f, .15f, flipY = true), SeasonMount(.52f, 0f, .47f, .60f, .50f), .25f, .24f)
    app.pulse.ui.PulseUiTheme.WINTER -> BotanicalAppearance("Winter Snow", R.drawable.winter_snow_bough, R.drawable.winter_drift,
        SeasonMount(.78f, 1f, 0f, .88f, .29f), SeasonMount(1.20f, .5f, 1f, .50f, .60f), .31f, .21f)
    else -> null
}

/** Both the live native backdrop and the chooser use these exact scene mounts. No timer,
 * web layer or hit target; Increase Contrast doesn't decode or draw decorative plates. */
@Composable
internal fun botanicalSurface(
    theme: app.pulse.ui.PulseUiTheme, autumn: Modifier, dark: Boolean = true, preview: Boolean = false,
): Modifier {
    val appearance = botanicalAppearance(theme) ?: return autumn
    val highContrast = app.pulse.ui.LocalPulseHighContrast.current
    val pageBase = theme.pageBase(dark)
    if (highContrast) return Modifier.background(pageBase)
    val artwork = ImageBitmap.imageResource(appearance.drawable)
    val material = ImageBitmap.imageResource(appearance.material)
    val classic = appearance.preserveAutumnGround
    val canvas = Modifier.drawWithCache {
        val w = size.width
        val h = size.height
        val u = minOf(w, h)
        val pageTop = if (dark) theme.pageBaseDarkTop ?: pageBase else Color.White
        val ground = if (classic) null else Brush.verticalGradient(listOf(pageTop, pageBase), endY = h.coerceAtLeast(1f))
        val atmosphere = if (classic) null else Brush.radialGradient(
            listOf(theme.accent(dark).copy(alpha = if (dark) .11f else .075f), Color.Transparent),
            center = Offset(w * appearance.canopy.anchorX, h * .09f),
            radius = (maxOf(w, h) * .57f).coerceAtLeast(1f),
        )
        // Alpha-only underlays; they never recolor user media. Wide layouts keep quantities
        // proportional to their shorter dimension instead of stretching a phone background.
        fun mounted(image: ImageBitmap, mount: SeasonMount): Pair<IntOffset, IntSize> {
            val span = (u * mount.width).toInt().coerceAtLeast(1)
            val height = (span.toFloat() * image.height / image.width).toInt().coerceAtLeast(1)
            val x = (w * mount.anchorX - span * mount.pivotX).toInt()
            val y = (h * mount.anchorY - height * mount.pivotY).toInt()
            return IntOffset(x, y) to IntSize(span, height)
        }
        val top = mounted(artwork, appearance.canopy)
        val edge = mounted(material, appearance.detail)
        val intensity = if (preview) 2.1f else if (dark) 1f else .70f
        onDrawBehind {
            if (ground != null) drawRect(ground)
            if (atmosphere != null) drawRect(atmosphere)
            clipRect(left = 0f, top = 0f, right = w, bottom = h) {
                drawImage(image = material, dstOffset = edge.first, dstSize = edge.second,
                    alpha = (appearance.detailAlpha * intensity).coerceAtMost(1f))
                val center = Offset(top.first.x + top.second.width / 2f, top.first.y + top.second.height / 2f)
                scale(if (appearance.canopy.flipX) -1f else 1f, if (appearance.canopy.flipY) -1f else 1f, center) {
                    drawImage(image = artwork, dstOffset = top.first, dstSize = top.second,
                        alpha = (appearance.canopyAlpha * intensity).coerceAtMost(1f))
                }
            }
        }
    }
    return if (classic) autumn.then(canvas) else canvas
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
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, Color(0xB30D0906), 0xD9211824, 0xD9172425)
    val incoming: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleIn, 0xFF322438, 0xFF243535)
    val outgoing: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleOut, 0xFFF6E8F1, 0xFFE4F1EA)
    val faint: Color
        @Composable get() = control(MirrorArt.Faint, 0xFFAA96A6, 0xFF8DA8A1)
    val sheet: Color
        @Composable get() = control(Color(0xF21C1610), 0xF2211824, 0xF2172425)
    val field: Color
        @Composable get() = if(app.pulse.ui.LocalPulseHighContrast.current)control(Color(0xFF30241D),0xFF36293B,0xFF2B3B3C)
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
            app.pulse.ui.PulseUiTheme.GLASS -> Color(0xE62A2019)
            else -> this.field
        }
    val composerFocus: Color
        @Composable get() = control(Color(0x73FFB86B), 0x89F2AAC8, 0x89B7D6C6)
    val composerRim: Color
        @Composable get() = when (app.pulse.ui.LocalPulseUiTheme.current) {
            app.pulse.ui.PulseUiTheme.GLASS -> Color(0x4D957C6C)
            else -> border
        }
    val selectionLow: Color
        @Composable get() = control(Color(0x26FFB86B), 0x2CF2AAC8, 0x2CB7D6C6)
    val selectionRing: Color
        @Composable get() = control(Color(0x73FFB86B), 0x73F2AAC8, 0x73B7D6C6)

    val fab: Brush
        @Composable get() {
            val theme = app.pulse.ui.LocalPulseUiTheme.current
            return Brush.linearGradient(
                when (theme) {
                    app.pulse.ui.PulseUiTheme.SAKURA -> listOf(Color(0xFFA74877), Color(0xFF773660))
                    app.pulse.ui.PulseUiTheme.BIRCH -> listOf(Color(0xFF4B7668), Color(0xFF35576A))
                    app.pulse.ui.PulseUiTheme.WINTER -> listOf(Color(0xFF426C89), Color(0xFF344B67))
                    else -> listOf(Color(0xFFF0A35C), Color(0xFFD95F22))
                },
            )
        }
}


/** Shared chrome for settings around a profile's own photos, aura, and audio. */
@Composable
internal fun Modifier.profileSeasonalPanel(): Modifier {
    val shape = RoundedCornerShape(18.dp)
    return clip(shape).background(BotanicalChrome.panel).border(1.dp, BotanicalChrome.border, shape)
}
