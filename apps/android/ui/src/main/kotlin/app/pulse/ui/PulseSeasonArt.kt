package app.pulse.ui

import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.res.imageResource
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.padding
import androidx.compose.ui.unit.dp
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color

/** Physical placement, not layout direction: the original light always falls from one side.
 * The signed pivot may lie beyond the viewport; only the visible edge is published as artwork. */
internal data class SeasonMount(
    val width: Float, val anchorX: Float, val anchorY: Float, val pivotX: Float, val pivotY: Float,
    val flipX: Boolean = false, val flipY: Boolean = false,
)
class PulseSeasonArt internal constructor(
    val title: String, val drawable: Int, internal val material: Int, internal val canopy: SeasonMount, internal val detail: SeasonMount,
    internal val canopyAlpha: Float, internal val detailAlpha: Float, internal val preserveAutumnGround: Boolean = false,
)

fun pulseSeasonArt(theme: PulseUiTheme): PulseSeasonArt? = when (theme) {
    PulseUiTheme.GLASS -> PulseSeasonArt("Autumn", R.drawable.maple_canopy, R.drawable.maple_keys,
        SeasonMount(.82f, 1f, 0f, .84f, .22f, flipX = true, flipY = true), SeasonMount(.55f, 0f, .72f, .32f, .50f), .29f, .22f, true)
    PulseUiTheme.SAKURA -> PulseSeasonArt("Cherry Blossom", R.drawable.yoshino_canopy, R.drawable.yoshino_water,
        SeasonMount(.85f, 0f, 0f, .22f, .24f, flipY = true), SeasonMount(.69f, 1f, .58f, .56f, .45f), .29f, .19f)
    PulseUiTheme.BIRCH -> PulseSeasonArt("Silver Birch", R.drawable.birch_canopy, R.drawable.birch_paper,
        SeasonMount(.73f, 1f, 0f, .53f, .15f, flipY = true), SeasonMount(.52f, 0f, .47f, .60f, .50f), .25f, .24f)
    PulseUiTheme.WINTER -> PulseSeasonArt("Winter Snow", R.drawable.winter_snow_bough, R.drawable.winter_drift,
        SeasonMount(.78f, 1f, 0f, .88f, .29f), SeasonMount(1.20f, .5f, 1f, .50f, .60f), .31f, .21f)
    else -> null
}

/** Action inks are distinct from artwork swatches: a color light enough to depict maple
 * on a dark branch is not necessarily readable as button text on light paper. */
internal data class SeasonControls(val action:Color,val alternate:Color,val detail:Color,val danger:Color)
internal fun PulseUiTheme.seasonControls(dark:Boolean,raised:Boolean=false):SeasonControls? {
    fun ink(hex:Long):Color {
        val c=Color(hex)
        if(!raised) return c
        fun channel(x:Float)=if(dark) x+(1f-x)*.32f else x*.68f
        return Color(channel(c.red),channel(c.green),channel(c.blue),1f)
    }
    val danger=ink(if(dark) 0xFFFFABB7 else 0xFF942B40)
    return when(this) {
        PulseUiTheme.GLASS -> if(dark) SeasonControls(ink(0xFFFFBD75),ink(0xFFF2A489),ink(0xFFCBD69F),danger)
            else SeasonControls(ink(0xFF77401D),ink(0xFF873823),ink(0xFF4B552E),danger)
        PulseUiTheme.SAKURA -> if(dark) SeasonControls(ink(0xFFF4AFCE),ink(0xFFD8AECF),ink(0xFFACD5BB),danger)
            else SeasonControls(ink(0xFF793554),ink(0xFF70415F),ink(0xFF315E52),danger)
        PulseUiTheme.BIRCH -> if(dark) SeasonControls(ink(0xFFB7DEC9),ink(0xFFB5D6E6),ink(0xFFD8B3CD),danger)
            else SeasonControls(ink(0xFF355D4E),ink(0xFF37596D),ink(0xFF6F4864),danger)
        PulseUiTheme.WINTER -> if(dark) SeasonControls(ink(0xFFB6D9F2),ink(0xFFC1C9ED),ink(0xFFEBB9C9),danger)
            else SeasonControls(ink(0xFF345770),ink(0xFF515577),ink(0xFF784256),danger)
        else -> null
    }
}

/** A season has an identifying silhouette as well as a color. These original two-cut
 * engravings are decorative; selection is always represented independently by the host. */
@Composable
fun PulseSeasonImprint(theme: PulseUiTheme, modifier: Modifier = Modifier, dark: Boolean = true) {
    val resource = when (theme) {
        PulseUiTheme.GLASS -> R.drawable.season_seal_maple
        PulseUiTheme.SAKURA -> R.drawable.season_seal_yoshino
        PulseUiTheme.BIRCH -> R.drawable.season_seal_birch
        PulseUiTheme.WINTER -> R.drawable.season_seal_rime
        else -> return
    }
    val ink = theme.seasonControls(dark, LocalPulseHighContrast.current) ?: return
    androidx.compose.material3.Icon(
        painter = androidx.compose.ui.res.painterResource(resource),
        contentDescription = null,
        tint = ink.action,
        modifier = modifier
            .background(theme.pageBase(dark), androidx.compose.foundation.shape.RoundedCornerShape(4.dp))
            .padding(2.dp),
    )
}

val PulseUiTheme.appearanceDetail:String get()=when(this) {
    PulseUiTheme.GLASS -> "Copper and crimson maple leaves above a ground of dark amber and maple keys."
    PulseUiTheme.SAKURA -> "Yoshino blossoms cross the upper edge; a petal reflection rests in the water below."
    PulseUiTheme.BIRCH -> "Fine silver-birch leaves meet a strip of pale, marked bark and soft sage."
    PulseUiTheme.WINTER -> "An ice-blue bough gives way to a low bank of snow, with a hint of winter berry."
    else -> detail
}

/** Both the live native backdrop and the chooser use these exact scene mounts. No timer,
 * web layer or hit target; Increase Contrast doesn't decode or draw decorative plates. */
@Composable
fun pulseSeasonSurface(
    theme: PulseUiTheme, autumn: Modifier, dark: Boolean = true, preview: Boolean = false,
): Modifier {
    val appearance = pulseSeasonArt(theme) ?: return autumn
    val highContrast = LocalPulseHighContrast.current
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
