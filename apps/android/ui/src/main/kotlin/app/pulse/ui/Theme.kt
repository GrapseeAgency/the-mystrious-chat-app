package app.pulse.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import android.database.ContentObserver
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.compositeOver
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/**
 * Pulse design tokens - the native translation of the web design language.
 *
 * R2-C item 3 - the FIVE locked design languages of the web (R25) now ride
 * this file too: `PulseUiTheme` is the port of src/lib/ui-theme.ts:35-76 +
 * the per-theme token blocks in globals.css (`[data-ui='ui-*']`: accent,
 * accent-2, radius-panel, page-bg, panel-bg, panel-border + the motion
 * personality). The selection persists under the SAME web key
 * (`pulse.uiTheme.v2`, same value strings) via PulsePrefsLocalStore; the
 * app shell reads it and hands it to [PulseTheme]. Light/dark stays
 * orthogonal, exactly like the web's next-themes split.
 */
enum class PulseUiThemeMotion { ELASTIC, CRISP, QUIET, PLAYFUL, GLIDE }

/**
 * One radial wash of the theme page backdrop (a CSS `radial-gradient`
 * layer): center/radius are FRACTIONS of the canvas, resolved at draw time.
 */
data class PulsePageRadial(
    val colors: List<Color>,
    val centerX: Float,
    val centerY: Float,
    val radiusFactor: Float,
)

/**
 * The five design languages (web UI_THEMES order verbatim). Colors are the
 * web tokens: `accent`/`accent2` are the ui-theme.ts swatch pairs; page/panel
 * values come from the globals.css light/dark token blocks per theme.
 */
enum class PulseUiTheme(
    /** The web value string - persisted verbatim under `pulse.uiTheme.v2`. */
    val id: String,
    val label: String,
    val tagline: String,
    /** One-line description for pickers (web `detail`). */
    val detail: String,
    /** Motion personality (web `motion`). */
    val motion: PulseUiThemeMotion,
    val accentLight: Color,
    val accent2Light: Color,
    val accentDark: Color,
    val accent2Dark: Color,
    /** The shared panel corner radius (web --ui-radius-panel, 28dp base). */
    val radiusPanel: Dp,
    /** Flat or linear base of the page backdrop, per mode. */
    val pageBaseLight: Color,
    val pageBaseDark: Color,
    val pageBaseLightTop: Color?,
    val pageBaseDarkTop: Color?,
    /** Radial washes layered above the base (glass/dynamic/aero). */
    val radialsLight: List<PulsePageRadial>,
    val radialsDark: List<PulsePageRadial>,
    /** Panel fill/border (web --ui-panel-bg / --ui-panel-border). */
    val panelBgLight: Color,
    val panelBorderLight: Color,
    val panelBgDark: Color,
    val panelBorderDark: Color,
) {
    GLASS(
        id = "glass",
        label = "Immersive Glass",
        tagline = "Glassmorphic Chat UI",
        detail = "Layered frosted glass, aurora backdrop, specular edges, elastic motion.",
        motion = PulseUiThemeMotion.ELASTIC,
        // EMB-B: the brand accent is the ember pair now - amber glow on dark,
        // burnt ember on light - so every Material-tinted control matches the
        // sunset reference language without per-screen overrides.
        accentLight = Color(0xFFC9762B),
        accent2Light = Color(0xFFE08A3C),
        accentDark = Color(0xFFFFB86B),
        accent2Dark = Color(0xFFFF7A3D),
        radiusPanel = 28.dp,
        pageBaseLight = Color(0xFFFBF6F0),
        // EMB-B: warm near-black brown base (Ember BackdropBase) instead of
        // the green-cast carbon; the ember screens paint their gradient on top.
        pageBaseDark = Color(0xFF150F0B),
        pageBaseLightTop = null,
        pageBaseDarkTop = Color(0xFF33241B),
        radialsLight = listOf(
            PulsePageRadial(listOf(Color(0x2BE08A3C), Color.Transparent), 0.12f, -0.08f, 1.20f),
            PulsePageRadial(listOf(Color(0x22FF7A3D), Color.Transparent), 0.96f, 0.12f, 1.00f),
            PulsePageRadial(listOf(Color(0x1AD97706), Color.Transparent), 0.50f, 1.12f, 0.90f),
        ),
        // EMB-B: the sunset glow washes (warm brown + amber bleed).
        radialsDark = listOf(
            PulsePageRadial(listOf(Color(0x42FFB86B), Color.Transparent), 0.10f, -0.10f, 1.20f),
            PulsePageRadial(listOf(Color(0x2EFF7A3D), Color.Transparent), 0.96f, 0.08f, 1.00f),
            PulsePageRadial(listOf(Color(0x297A4E33), Color.Transparent), 0.50f, 1.12f, 1.00f),
        ),
        panelBgLight = Color(0x8CFFFFFF),
        panelBorderLight = Color(0x1A2A1E14),
        // Elevated warm panel over the locked 8% white hairline border.
        panelBgDark = Color(0x991E1610),
        panelBorderDark = Color(0x17FFFFFF),
    ),
    KINETIC(
        id = "kinetic",
        label = "Kinetic",
        tagline = "Kinetic UI",
        detail = "High-contrast ink, sharp corners, bold type, whip-crack springs.",
        motion = PulseUiThemeMotion.CRISP,
        accentLight = Color(0xFF18181B),
        accent2Light = Color(0xFFF43F5E),
        accentDark = Color(0xFFFAFAFA),
        accent2Dark = Color(0xFFF43F5E),
        radiusPanel = 14.dp,
        pageBaseLight = Color(0xFFF4F4F5),
        pageBaseDark = Color(0xFF111113),
        pageBaseLightTop = Color(0xFFFAFAFA),
        pageBaseDarkTop = Color(0xFF0A0A0A),
        radialsLight = emptyList(),
        radialsDark = emptyList(),
        panelBgLight = Color(0xFFFFFFFF),
        panelBorderLight = Color(0xD1000000),
        panelBgDark = Color(0xFF101012),
        panelBorderDark = Color(0xD9FFFFFF),
    ),
    MINIMAL(
        id = "minimal",
        label = "Quiet Minimal",
        tagline = "Motion-Driven Minimalist UI",
        detail = "Hairlines and whitespace. Motion whispers, structure speaks.",
        motion = PulseUiThemeMotion.QUIET,
        accentLight = Color(0xFF52525B),
        accent2Light = Color(0xFFA1A1AA),
        accentDark = Color(0xFF52525B),
        accent2Dark = Color(0xFFA1A1AA),
        radiusPanel = 22.dp,
        pageBaseLight = Color(0xFFFBFBFC),
        pageBaseDark = Color(0xFF0C0C0E),
        pageBaseLightTop = null,
        pageBaseDarkTop = null,
        radialsLight = emptyList(),
        radialsDark = emptyList(),
        panelBgLight = Color(0xEBFFFFFF),
        panelBorderLight = Color(0x0F000000),
        panelBgDark = Color(0xE6141417),
        panelBorderDark = Color(0x12FFFFFF),
    ),
    DYNAMIC(
        id = "dynamic",
        label = "Dynamic",
        tagline = "Dynamic Minimalism",
        detail = "Soft neutrals with vivid gradient accents and playful bounce.",
        motion = PulseUiThemeMotion.PLAYFUL,
        accentLight = Color(0xFFF59E0B),
        accent2Light = Color(0xFFEC4899),
        accentDark = Color(0xFFF59E0B),
        accent2Dark = Color(0xFFEC4899),
        radiusPanel = 26.dp,
        pageBaseLight = Color(0xFFFAF9F7),
        pageBaseDark = Color(0xFF0C0B0D),
        pageBaseLightTop = null,
        pageBaseDarkTop = null,
        radialsLight = listOf(
            PulsePageRadial(listOf(Color(0x1AF59E0B), Color.Transparent), 0.08f, 0.00f, 1.10f),
            PulsePageRadial(listOf(Color(0x1AEC4899), Color.Transparent), 0.92f, 1.00f, 1.10f),
        ),
        radialsDark = listOf(
            PulsePageRadial(listOf(Color(0x14F59E0B), Color.Transparent), 0.08f, 0.00f, 1.10f),
            PulsePageRadial(listOf(Color(0x17EC4899), Color.Transparent), 0.92f, 1.00f, 1.10f),
        ),
        panelBgLight = Color(0xD1FFFFFF),
        panelBorderLight = Color(0x0F000000),
        panelBgDark = Color(0xC718161A),
        panelBorderDark = Color(0x14FFFFFF),
    ),
    AERO(
        id = "aero",
        label = "Aero Kinetic",
        tagline = "Kinetic Minimalist Interface",
        detail = "Frost-stroke panels on cool graphite, gliding inertia.",
        motion = PulseUiThemeMotion.GLIDE,
        accentLight = Color(0xFF38BDF8),
        accent2Light = Color(0xFF818CF8),
        accentDark = Color(0xFF38BDF8),
        accent2Dark = Color(0xFF818CF8),
        radiusPanel = 24.dp,
        pageBaseLight = Color(0xFFEEF1F6),
        pageBaseDark = Color(0xFF0E1118),
        pageBaseLightTop = Color(0xFFF4F7FA),
        pageBaseDarkTop = Color(0xFF0B0E13),
        radialsLight = listOf(
            PulsePageRadial(listOf(Color(0x1A38BDF8), Color.Transparent), 0.50f, 0.00f, 1.30f),
        ),
        radialsDark = listOf(
            PulsePageRadial(listOf(Color(0x1738BDF8), Color.Transparent), 0.50f, 0.00f, 1.30f),
        ),
        panelBgLight = Color(0x8CFFFFFF),
        panelBorderLight = Color(0x38818CF8),
        panelBgDark = Color(0x9911151E),
        panelBorderDark = Color(0x33818CF8),
    ),
    SAKURA(
        id = "sakura",
        label = "Cherry Blossom",
        tagline = "Botanical",
        detail = "Pale petals, ink-dark branches and a soft spring glow.",
        motion = PulseUiThemeMotion.QUIET,
        accentLight = Color(0xFF8A345C),
        accent2Light = Color(0xFFA54569),
        accentDark = Color(0xFFF2AAC8),
        accent2Dark = Color(0xFFC792BB),
        radiusPanel = 28.dp,
        pageBaseLight = Color(0xFFFFF4F6),
        pageBaseDark = Color(0xFF15121D),
        pageBaseLightTop = Color(0xFFFBE2EA),
        pageBaseDarkTop = Color(0xFF2A2032),
        radialsLight = emptyList(),
        radialsDark = emptyList(),
        panelBgLight = Color(0xD9FFFFFF),
        panelBorderLight = Color(0x22332233),
        panelBgDark = Color(0xD9221928),
        panelBorderDark = Color(0x24FFFFFF),
    ),
    BIRCH(
        id = "birch",
        label = "Silver Birch",
        tagline = "Botanical",
        detail = "Silver bark, a veil of mist and muted sage.",
        motion = PulseUiThemeMotion.QUIET,
        accentLight = Color(0xFF395F53),
        accent2Light = Color(0xFF4B7566),
        accentDark = Color(0xFFB7D6C6),
        accent2Dark = Color(0xFF9EB5C5),
        radiusPanel = 28.dp,
        pageBaseLight = Color(0xFFF2F6F1),
        pageBaseDark = Color(0xFF121A20),
        pageBaseLightTop = Color(0xFFE0EBE4),
        pageBaseDarkTop = Color(0xFF263738),
        radialsLight = emptyList(),
        radialsDark = emptyList(),
        panelBgLight = Color(0xD9FFFFFF),
        panelBorderLight = Color(0x22332233),
        panelBgDark = Color(0xD9182527),
        panelBorderDark = Color(0x24FFFFFF),
    ),
    WINTER(
        id = "winter",
        label = "Winter Snow",
        tagline = "Botanical",
        detail = "Snow rests on a spruce bough above blue-slate ink.",
        motion = PulseUiThemeMotion.QUIET,
        accentLight = Color(0xFF305A75),
        accent2Light = Color(0xFF485A78),
        accentDark = Color(0xFFBFDBED),
        accent2Dark = Color(0xFFB3C1DB),
        radiusPanel = 28.dp,
        pageBaseLight = Color(0xFFF2F7FA),
        pageBaseDark = Color(0xFF101A25),
        pageBaseLightTop = Color(0xFFE4EEF5),
        pageBaseDarkTop = Color(0xFF253746),
        radialsLight = emptyList(),
        radialsDark = emptyList(),
        panelBgLight = Color(0xD9FFFFFF),
        panelBorderLight = Color(0x24233746),
        panelBgDark = Color(0xD91B2935),
        panelBorderDark = Color(0x24FFFFFF),
    );

    val isSeasonal: Boolean get() = this == GLASS || this == SAKURA || this == BIRCH || this == WINTER

    fun accent(dark: Boolean): Color = if (dark) accentDark else accentLight
    fun accent2(dark: Boolean): Color = if (dark) accent2Dark else accent2Light
    fun pageBase(dark: Boolean): Color = if (dark) pageBaseDark else pageBaseLight
    fun pageBaseTop(dark: Boolean): Color? = if (dark) pageBaseDarkTop else pageBaseLightTop
    fun radials(dark: Boolean): List<PulsePageRadial> = if (dark) radialsDark else radialsLight
    fun panelBg(dark: Boolean): Color = if (dark) panelBgDark else panelBgLight
    fun panelBorder(dark: Boolean): Color = if (dark) panelBorderDark else panelBorderLight

    /** Opaque surface for Material panels: the translucent panel fill over the base. */
    fun surface(dark: Boolean): Color = panelBg(dark).compositeOver(pageBase(dark))

    /** The page backdrop - vertical base (web linear-gradients) + radial washes. */
    fun pageBrush(dark: Boolean): Brush {
        val top = pageBaseTop(dark)
        val base = if (top != null) {
            Brush.verticalGradient(listOf(top, pageBase(dark)))
        } else {
            SolidColor(pageBase(dark))
        }
        val washes = radials(dark)
        if (washes.isEmpty()) return base
        // Compose draws one Brush per node - layered washes ride
        // Modifier.pulseUiThemePageBackground below; a lone-wash fallback
        // keeps plain .background(theme.pageBrush(dark)) callers honest.
        return if (washes.size == 1) {
            Brush.radialGradient(washes[0].colors)
        } else {
            base
        }
    }

    companion object {
        fun fromId(raw: String?): PulseUiTheme = entries.firstOrNull { it.id == raw } ?: GLASS
    }
}

/** Current design language - provided by [PulseTheme], read by any surface. */
val LocalPulseUiTheme = staticCompositionLocalOf { PulseUiTheme.GLASS }

/** The account's Reduce Motion preference, combined with the system setting. */
val LocalPulseReducedMotion = staticCompositionLocalOf { false }
val LocalPulseGentleMotion = staticCompositionLocalOf { false }
/** Decorative continuous motion only; not a source for a status, recording clock or progress value. */
val LocalPulseAmbientMotion = staticCompositionLocalOf { false }

/** OS signal kept separate so Settings can explain what overrides the app switch. */
val LocalPulseSystemReducedMotion = staticCompositionLocalOf { false }

/** App-owned modal chrome. Leaves media and system-owned UI alone. */
@Composable
fun seasonalModalBase(fallback: Color, dark: Boolean = true): Color {
    val theme = LocalPulseUiTheme.current
    return if (theme.isSeasonal) theme.pageBase(dark) else fallback
}

/** Neutral call controls inherit the theme without swapping live/end states. */
@Composable
fun seasonalControlSurface(fallback: Color): Color {
    val theme = LocalPulseUiTheme.current
    return if (theme.isSeasonal) theme.panelBgDark else fallback
}


/** Accent for an active app-owned control on an intentionally dark call surface.
 * The caller keeps accept, hang-up, and media indicators semantically distinct. */
@Composable
fun seasonalCallSelection(fallback: Color): Color {
    val theme = LocalPulseUiTheme.current
    return theme.seasonControls(dark = true, raised = LocalPulseHighContrast.current)?.action ?: fallback
}


private val Ink = Color(0xFF09090B)

private data class SeasonalInk(
    val onSurface: Color,
    val secondaryInk: Color,
    val material: Color,
    val accentContainer: Color,
    val outline: Color,
)

/** Explicit paired foreground and surface roles, in the active color scheme.
 * Media, warning and destructive colors are not affected by these roles. */
private fun PulseUiTheme.seasonalInk(dark: Boolean): SeasonalInk? = when (this) {
    PulseUiTheme.GLASS -> if (dark) {
        SeasonalInk(Color(0xFFF5EFE8), Color(0xFFCCBCAF), Color(0xFF2A2019), Color(0xFF39271C), Color(0xFF957C6C))
    } else {
        SeasonalInk(Color(0xFF241811), Color(0xFF584235), Color(0xFFF4E7DD), Color(0xFFF4DDC9), Color(0xFF8A6D5D))
    }
    PulseUiTheme.SAKURA -> if (dark) {
        SeasonalInk(Color(0xFFF8EFF6), Color(0xFFD2BCCF), Color(0xFF31243B), Color(0xFF422A40), Color(0xFFA0849B))
    } else {
        SeasonalInk(Color(0xFF2B1728), Color(0xFF613E54), Color(0xFFF7E8EF), Color(0xFFF3DAE8), Color(0xFF8C687E))
    }
    PulseUiTheme.BIRCH -> if (dark) {
        SeasonalInk(Color(0xFFECF5F1), Color(0xFFBBCDC7), Color(0xFF263738), Color(0xFF304340), Color(0xFF839F96))
    } else {
        SeasonalInk(Color(0xFF142720), Color(0xFF39564D), Color(0xFFE8F0EB), Color(0xFFDDEBE2), Color(0xFF6C8679))
    }
    PulseUiTheme.WINTER -> if (dark) {
        SeasonalInk(Color(0xFFF0F5FA), Color(0xFFBDCFDC), Color(0xFF253746), Color(0xFF2D4354), Color(0xFF91A5B5))
    } else {
        SeasonalInk(Color(0xFF152633), Color(0xFF3E5364), Color(0xFFE5EDF3), Color(0xFFD9E8F3), Color(0xFF6F8290))
    }
    else -> null
}

/** Existing standard room is a deliberately dark reading surface. Choose ink and
 * material as pairs; never recolor account avatars, media, explicit wallpaper or statuses. */
data class PulseRoomInk(
    val action: Color, val gradient: List<Color>, val onAction: Color, val author: Color,
    val incoming: Color, val outgoing: Color, val body: Color, val metadata: Color,
    val composer: Color, val roundAction: Color, val card: Color, val rule: Color, val glassRule: Color,
)

@Composable
fun rememberPulseRoomInk(): PulseRoomInk {
    val theme = LocalPulseUiTheme.current
    val raised = LocalPulseHighContrast.current
    return remember(theme, raised) {
        val selected = theme.seasonalInk(dark = true)
        if (selected == null || (theme == PulseUiTheme.GLASS && !raised)) {
            PulseRoomInk(EmberPalette.Amber, EmberPalette.Gradient, pulseInkOnAccent(EmberPalette.Amber),
                EmberPalette.SenderName, EmberPalette.BubbleIn, EmberPalette.BubbleOut, Color.White,
                if (raised) Color.White else Color(0xFFB8AFA8), EmberPalette.PillFill, EmberPalette.FabFill,
                if (raised) EmberPalette.BubbleIn else EmberPalette.CardFill,
                if (raised) Color(0xFFAD9D90) else EmberPalette.Hairline,
                if (raised) Color(0xFFAD9D90) else EmberPalette.GlassBorder)
        } else {
            val action = theme.accentDark
            val stroke = if (raised) selected.outline else selected.outline.copy(alpha = .48f)
            PulseRoomInk(action, listOf(action, theme.accent2Dark), pulseInkOnAccent(action), action,
                selected.material, selected.accentContainer,
                if (raised) Color.White else selected.onSurface,
                if (raised) selected.onSurface else selected.secondaryInk,
                theme.surface(true), selected.material, if (raised) selected.material else selected.material.copy(alpha = .94f),
                stroke, if (raised) stroke else selected.outline.copy(alpha = .60f))
        }
    }
}

/** Pick the stronger of two opaque foregrounds by relative luminance. */
fun pulseInkOnAccent(background: Color): Color {
    fun contrast(ink: Color): Float {
        val light = maxOf(ink.luminance(), background.luminance())
        val dark = minOf(ink.luminance(), background.luminance())
        return (light + .05f) / (dark + .05f)
    }
    return if (contrast(Ink) >= contrast(Color.White)) Ink else Color.White
}

private fun lightScheme(theme: PulseUiTheme) = with(theme) {
    val accent = accentLight
    val accent2 = accent2Light
    val roles = seasonalInk(dark = false)
    val material = roles?.material ?: Color(0xFFF0F0EE)
    val surfaceBase = surface(dark = false)
    val fg = roles?.onSurface ?: Ink
    lightColorScheme(
        primary = accent,
        onPrimary = pulseInkOnAccent(accent),
        primaryContainer = roles?.accentContainer ?: lerp(pageBaseLight, accent, 0.18f),
        onPrimaryContainer = roles?.onSurface ?: lerp(accent, Color.Black, 0.55f),
        secondary = accent2,
        onSecondary = pulseInkOnAccent(accent2),
        secondaryContainer = if (roles != null) lerp(roles.accentContainer, material, 0.48f)
            else lerp(pageBaseLight, accent2, 0.18f),
        onSecondaryContainer = roles?.onSurface ?: lerp(accent2, Color.Black, 0.55f),
        tertiary = Color(0xFF8B5CF6),
        error = Color(0xFFE11D48),
        background = pageBaseLight,
        onBackground = fg,
        surface = surfaceBase,
        onSurface = fg,
        surfaceVariant = material,
        onSurfaceVariant = roles?.secondaryInk ?: Color(0xFF52525B),
        surfaceContainerLowest = lerp(surfaceBase, Color.White, 0.28f),
        surfaceContainerLow = lerp(surfaceBase, material, 0.26f),
        surfaceContainer = lerp(surfaceBase, material, 0.55f),
        surfaceContainerHigh = lerp(surfaceBase, material, 0.79f),
        surfaceContainerHighest = material,
        surfaceTint = accent,
        outline = roles?.outline ?: Color(0xFF767680),
        outlineVariant = panelBorderLight,
    )
}

private fun darkScheme(theme: PulseUiTheme) = with(theme) {
    val accent = accentDark
    val accent2 = accent2Dark
    val roles = seasonalInk(dark = true)
    val material = roles?.material ?: Color(0xFF2A2019)
    val surfaceBase = surface(dark = true)
    val fg = roles?.onSurface ?: Color(0xFFF5EFE8)
    darkColorScheme(
        primary = accent,
        onPrimary = pulseInkOnAccent(accent),
        primaryContainer = roles?.accentContainer ?: lerp(Color(0xFF1E1610), accent, 0.30f),
        onPrimaryContainer = roles?.onSurface ?: lerp(accent, Color.White, 0.72f),
        secondary = accent2,
        onSecondary = pulseInkOnAccent(accent2),
        secondaryContainer = if (roles != null) lerp(roles.accentContainer, material, 0.48f)
            else lerp(Color(0xFF1E1610), accent2, 0.30f),
        onSecondaryContainer = roles?.onSurface ?: lerp(accent2, Color.White, 0.72f),
        tertiary = Color(0xFFA78BFA),
        error = Color(0xFFFF5C6C),
        background = pageBaseDark,
        onBackground = fg,
        surface = surfaceBase,
        onSurface = fg,
        surfaceVariant = material,
        onSurfaceVariant = roles?.secondaryInk ?: Color(0xFFB8A89A),
        surfaceContainerLowest = lerp(pageBaseDark, Color.Black, 0.14f),
        surfaceContainerLow = lerp(surfaceBase, material, 0.26f),
        surfaceContainer = lerp(surfaceBase, material, 0.55f),
        surfaceContainerHigh = lerp(surfaceBase, material, 0.79f),
        surfaceContainerHighest = material,
        surfaceTint = accent,
        outline = roles?.outline ?: Color(0xFF93939B),
        outlineVariant = panelBorderDark,
    )
}

private fun shapesFor(theme: PulseUiTheme): Shapes = Shapes(
    // R35 Neo: radii raised ~1.4x of the old scale (8/12/16/20) - cards sit
    // at 20-24dp via the feature screens, chips stay full-round, sheets 28dp.
    extraSmall = RoundedCornerShape(12),
    small = RoundedCornerShape(16),
    medium = RoundedCornerShape(22),
    large = RoundedCornerShape(28),
    // The shared panel radius IS the design language's silhouette.
    extraLarge = RoundedCornerShape(theme.radiusPanel),
)

@Composable
fun PulseTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    /** R2-C - the selected design language (web `pulse.uiTheme.v2` value). */
    uiTheme: PulseUiTheme = PulseUiTheme.GLASS,
    reducedMotion: Boolean = false,
    animationIntensity:String="standard",
    chatPhotoDownload:String="any",
    chatPhotoQuality:String="balanced",
    textSizeFloor:String="system",
    raisedContrast:Boolean=false,
    content: @Composable () -> Unit,
) {
    val resolver = androidx.compose.ui.platform.LocalContext.current.contentResolver
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    val key = Settings.Global.ANIMATOR_DURATION_SCALE
    fun readSystemReducedMotion(): Boolean =
        runCatching { Settings.Global.getFloat(resolver, key, 1f) == 0f }.getOrDefault(false)

    var systemReducedMotion by remember(resolver) { mutableStateOf(readSystemReducedMotion()) }
    DisposableEffect(resolver, lifecycle) {
        val observer = object : ContentObserver(Handler(Looper.getMainLooper())) {
            override fun onChange(selfChange: Boolean) {
                systemReducedMotion = readSystemReducedMotion()
            }
        }
        val observing = runCatching {
            resolver.registerContentObserver(Settings.Global.getUriFor(key), false, observer)
        }.isSuccess
        val resumeObserver = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) systemReducedMotion = readSystemReducedMotion()
        }
        lifecycle.addObserver(resumeObserver)
        systemReducedMotion = readSystemReducedMotion()
        onDispose {
            lifecycle.removeObserver(resumeObserver)
            if (observing) resolver.unregisterContentObserver(observer)
        }
    }
    val chatUnmetered=app.pulse.ui.media.rememberChatUnmetered(chatPhotoDownload=="unmetered")
    val systemContrast=rememberPulseSystemHighContrast()
    val highContrast=raisedContrast||systemContrast
    val visibility by lifecycle.currentStateFlow.collectAsState()
    val ambientAllowed=visibility.isAtLeast(Lifecycle.State.RESUMED) &&
        androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused && !highContrast &&
        !reducedMotion && !systemReducedMotion && animationIntensity=="standard"
    val originalScheme=if(darkTheme)darkScheme(uiTheme) else lightScheme(uiTheme)
    val controls=uiTheme.seasonControls(darkTheme,highContrast)
    val baseScheme=if(controls==null)originalScheme else with(originalScheme){
        val detailFill=lerp(surface,controls.detail,if(darkTheme).20f else .15f)
        val dangerFill=if(darkTheme) Color(0xFF49252D) else Color(0xFFFFE3E7)
        copy(primary=controls.action,onPrimary=pulseInkOnAccent(controls.action),
            secondary=controls.alternate,onSecondary=pulseInkOnAccent(controls.alternate),
            tertiary=controls.detail,onTertiary=pulseInkOnAccent(controls.detail),
            tertiaryContainer=detailFill,onTertiaryContainer=pulseInkOnAccent(detailFill),
            error=controls.danger,onError=pulseInkOnAccent(controls.danger),
            errorContainer=dangerFill,onErrorContainer=pulseInkOnAccent(dangerFill),
            inversePrimary=uiTheme.seasonControls(inverseSurface.luminance()<.5f,highContrast)?.action ?: inversePrimary,
            surfaceTint=controls.action)
    }
    val scheme=if(highContrast)baseScheme.copy(
        onSurface=pulseInkOnAccent(baseScheme.surface),
        onSurfaceVariant=pulseInkOnAccent(baseScheme.surfaceVariant),
        onBackground=pulseInkOnAccent(baseScheme.background),
        outline=if(darkTheme)Color(0xFFD0D3D2) else Color(0xFF414845),
        outlineVariant=if(darkTheme)Color(0xFF89918D) else Color(0xFF645E57),
    )else baseScheme
    val systemDensity=androidx.compose.ui.platform.LocalDensity.current
    val floor=when(textSizeFloor){"larger"->1.15f;"largest"->1.30f;else->0f}
    // Preserve the platform's own (possibly nonlinear) scaling whenever its
    // preference is larger. Never use the app slider to shrink system text.
    val density=remember(systemDensity,floor){
        if(floor>systemDensity.fontScale)androidx.compose.ui.unit.Density(systemDensity.density,floor)
        else systemDensity
    }
    androidx.compose.runtime.CompositionLocalProvider(
        app.pulse.ui.media.LocalChatPhotoDownload provides chatPhotoDownload,
        app.pulse.ui.media.LocalChatPhotoQuality provides app.pulse.ui.media.ChatPhotoQuality.from(chatPhotoQuality),
        app.pulse.ui.media.LocalChatUnmetered provides chatUnmetered,
        androidx.compose.ui.platform.LocalDensity provides density,
        LocalPulseUiTheme provides uiTheme,
        LocalPulseAmbientMotion provides ambientAllowed,
        LocalPulseHighContrast provides highContrast,
        LocalPulseSystemHighContrast provides systemContrast,
        LocalPulseReducedMotion provides (reducedMotion || systemReducedMotion || animationIntensity=="still"),
        LocalPulseGentleMotion provides (animationIntensity=="gentle"),
        LocalPulseSystemReducedMotion provides systemReducedMotion,
    ) {
        MaterialTheme(
            colorScheme = scheme,
            shapes = shapesFor(uiTheme),
            // R35 Neo - Space Grotesk carries the whole UI (PulseType.kt);
            // mono call sites opt into PulseMonoFamily explicitly.
            typography = pulseTypography(),
            content = content,
        )
    }
}

/**
 * R2-C - the theme's page backdrop, drawn on the app-shell root: the base
 * (flat or vertical, per the web linear-gradient) plus every radial wash
 * layered in draw order (glass's aurora blobs, dynamic's amber/pink, aero's
 * top beam). Resolves fraction geometry at draw time so it tracks the canvas.
 */
fun Modifier.pulseUiThemePageBackground(theme: PulseUiTheme, dark: Boolean): Modifier =
    this.drawBehind {
        val top = theme.pageBaseTop(dark)
        if (top != null) {
            drawRect(
                Brush.verticalGradient(listOf(top, theme.pageBase(dark)), startY = 0f, endY = size.height),
            )
        } else {
            drawRect(theme.pageBase(dark))
        }
        theme.radials(dark).forEach { radial ->
            drawRect(
                Brush.radialGradient(
                    colors = radial.colors,
                    center = Offset(size.width * radial.centerX, size.height * radial.centerY),
                    radius = size.maxDimension * radial.radiusFactor,
                ),
            )
        }
    }
