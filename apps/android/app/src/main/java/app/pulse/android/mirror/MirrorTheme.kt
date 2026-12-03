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
    if (theme == app.pulse.ui.PulseUiTheme.GLASS) return autumn.then(mapleCanopy())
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
        val veins = Path()
        val cores = Path()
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
            // Yoshino flower clusters are held out from the spreading wood on
            // slender pedicels. Each petal has the shallow cleft of a cherry.
            for ((index, pair) in sprays.withIndex()) {
                val (x, y) = pair
                for (bloom in 0 until 2 + index % 3) {
                    val angle = (index * 2.4f + bloom * 2.1f)
                    val cx = x*w + kotlin.math.cos(angle)*u*.036f
                    val cy = y*h + kotlin.math.sin(angle)*u*.038f
                    val scale = u * (.008f + ((index+bloom)%4)*.002f)
                    veins.moveTo(x*w,y*h)
                    veins.quadraticBezierTo(cx, y*h, cx, cy)
                    for (petal in 0 until 5) {
                        val rotation = angle + petal * 1.256637f
                        fun point(x: Float, y: Float) = Offset(
                            cx + scale*(x*kotlin.math.cos(rotation)-y*kotlin.math.sin(rotation)),
                            cy + scale*(x*kotlin.math.sin(rotation)+y*kotlin.math.cos(rotation)),
                        )
                        val p0=point(.12f,0f); val p1=point(.45f,-.65f); val p2=point(1.38f,-.60f)
                        val p3=point(1.31f,-.18f); val p4=point(1.14f,0f); val p5=point(1.31f,.18f)
                        val p6=point(1.38f,.60f); val p7=point(.45f,.65f)
                        details.moveTo(p0.x,p0.y)
                        details.quadraticBezierTo(p1.x,p1.y,p2.x,p2.y)
                        details.quadraticBezierTo(p3.x,p3.y,p4.x,p4.y)
                        details.quadraticBezierTo(p5.x,p5.y,p6.x,p6.y)
                        details.quadraticBezierTo(p7.x,p7.y,p0.x,p0.y)
                        details.close()
                    }
                    val core = scale*.19f
                    cores.addOval(androidx.compose.ui.geometry.Rect(cx-core,cy-core,cx+core,cy+core))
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
                    val mark = u * (.004f + .0025f * (step % 3))
                    details.moveTo(cx-mark,cy)
                    details.lineTo(cx+mark,cy-u*.002f)
                    details.lineTo(cx+mark*.44f,cy+u*.003f)
                    details.lineTo(cx-mark*.48f,cy+u*.004f)
                    details.close()
                    if (step <= 3 && index % 2 == step % 2) {
                        val direction = if (index < 3) 1f else -1f
                        val tip = cx + direction*u*.13f
                        veins.moveTo(cx,cy)
                        veins.quadraticBezierTo(tip,cy-u*.066f,tip+direction*u*.021f,cy-u*.005f)
                        for (leaf in 0..2) {
                            val lx = tip + direction*u*.02f*leaf
                            val ly = cy-u*(.018f-.010f*leaf)
                            val q = u*.01f
                            cores.moveTo(lx,ly-q)
                            cores.lineTo(lx-q*.4f,ly-q*.28f); cores.lineTo(lx-q*.29f,ly-q*.3f)
                            cores.lineTo(lx-q*.73f,ly+q*.43f); cores.lineTo(lx+q*.73f,ly+q*.43f)
                            cores.lineTo(lx+q*.29f,ly-q*.3f); cores.lineTo(lx+q*.4f,ly-q*.28f)
                            cores.close()
                        }
                    }
                }
            }
        }
        onDrawBehind {
            drawRect(base)
            drawRect(mist)
            if (cherry) drawPath(trunks, accent.copy(alpha=.16f), style=Stroke(width=u*.006f))
            else drawPath(trunks, accent.copy(alpha=.085f))
            drawPath(veins, accent.copy(alpha=.20f), style=Stroke(width=u*.002f))
            if (cherry) {
                drawPath(details, Color(0xFFFFE9F2).copy(alpha=.38f))
                drawPath(cores, Color(0xFFF5C192).copy(alpha=.53f))
            } else {
                drawPath(details, theme.pageBaseDark.copy(alpha=.70f))
                drawPath(cores, accent.copy(alpha=.26f))
            }
        }
    }
}


/** Colors sampled from the selected app theme, not from a room wallpaper.
 * The legacy palette is the fallback so a theme switch never rewrites room preferences. */
internal object BotanicalChrome {
    private fun pick(theme: app.pulse.ui.PulseUiTheme, autumn: Color, cherry: Long, birch: Long): Color =
        when (theme) {
            app.pulse.ui.PulseUiTheme.SAKURA -> Color(cherry)
            app.pulse.ui.PulseUiTheme.BIRCH -> Color(birch)
            else -> autumn
        }

    val accent: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Accent2, 0xFFF2AAC8, 0xFFB7D6C6)
    val text: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Text, 0xFFF8EFF6, 0xFFECF5F1)
    val muted: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Dim, 0xFFB9A7B6, 0xFFA1B7B2)
    val panel: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.Panel, 0xDC211824, 0xDC172425)
    val roomHeader: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, Color(0xB30D0906), 0xD9211824, 0xD9172425)
    val incoming: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleIn, 0xFF322438, 0xFF243535)
    val outgoing: Color
        @Composable get() = pick(app.pulse.ui.LocalPulseUiTheme.current, MirrorArt.BubbleOut, 0xFFF6E8F1, 0xFFE4F1EA)
    val fab: Brush
        @Composable get() {
            val theme = app.pulse.ui.LocalPulseUiTheme.current
            return Brush.linearGradient(
                when (theme) {
                    app.pulse.ui.PulseUiTheme.SAKURA -> listOf(Color(0xFFA74877), Color(0xFF773660))
                    app.pulse.ui.PulseUiTheme.BIRCH -> listOf(Color(0xFF4B7668), Color(0xFF35576A))
                    else -> listOf(Color(0xFFF0A35C), Color(0xFFD95F22))
                },
            )
        }
}


// Traced from the five-lobed silhouette and branching veins of sugar maple.
// Kept at the edges and off the central message/reading column.
private fun mapleCanopy(): Modifier = Modifier.drawWithCache {
    val width = size.width
    val height = size.height
    val unit = minOf(width, height)
    val lobes = listOf(0f to -1f, .18f to -.53f, .52f to -.66f, .47f to -.30f,
        .90f to -.19f, .58f to .11f, .65f to .35f, .27f to .33f, 0f to .61f,
        -.27f to .33f, -.65f to .35f, -.58f to .11f, -.90f to -.19f,
        -.47f to -.30f, -.52f to -.66f, -.18f to -.53f)
    val placements = listOf(Triple(.04f,.08f,-.62f), Triple(.11f,.13f,.37f),
        Triple(.92f,.04f,.69f), Triple(.98f,.17f,-.25f))
    val silhouettes = Path()
    val veins = Path()
    for ((index, placement) in placements.withIndex()) {
        val (x,y,angle) = placement
        val scale = unit*(.043f+.013f*(index%3))
        val c = kotlin.math.cos(angle)
        val d = kotlin.math.sin(angle)
        fun leafPoint(px: Float, py: Float) = Offset(x*width+scale*(px*c-py*d), y*height+scale*(px*d+py*c))
        for ((n, p) in lobes.withIndex()) {
            val pt = leafPoint(p.first,p.second)
            if (n == 0) silhouettes.moveTo(pt.x, pt.y) else silhouettes.lineTo(pt.x, pt.y)
        }
        silhouettes.close()
        val hub = leafPoint(0f,.32f)
        for (tip in listOf(0,2,4,12,14)) {
            val end = leafPoint(lobes[tip].first*.86f,lobes[tip].second*.86f)
            veins.moveTo(hub.x,hub.y)
            veins.lineTo(end.x,end.y)
        }
        val stem = leafPoint(0f,.80f)
        veins.moveTo(hub.x,hub.y); veins.lineTo(stem.x,stem.y)
    }
    onDrawBehind {
        drawPath(silhouettes, Color(0xFFC9723D).copy(alpha=.14f))
        drawPath(veins, Color(0xFFF3AC71).copy(alpha=.19f), style=Stroke(width=unit*.0017f))
    }
}
