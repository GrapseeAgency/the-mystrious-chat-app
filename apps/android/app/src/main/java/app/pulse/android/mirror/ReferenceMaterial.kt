package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.unit.dp

/** Shared layout contract for native surfaces; system bars are always real. */
internal object ReferenceMeasure {
    // Artwork footprints for the genuine Inbox rail, not button/touch overrides.
    val storyWidth = 54.dp
    val storyHeight = 68.dp
    val dockHeight = 60.dp
    val dockGap = 9.dp
    val albumWidth = 248.dp
    val albumHeight = 172.dp
    val composerHeight = 48.dp
    val contactRadius = 18.dp
}

/** Opt-in material for plain, default-theme rooms only. Authored wallpapers,
 * paid bubble looks, protected placeholders and high contrast keep their own ink. */
internal object ReferenceRoomInk {
    val sent = Color(0xFF120F10)
    val received = Color(0xD52A1D1D)
    val caption = Color(0xFFE8DCD4)
    val receipt = Color(0xFFFFDABE)
    val entry = Color(0xFF423534)
    val composerShelf = Color(0x58241C1C)
}

internal enum class ReferenceScene { Inbox, Room, Contact, Shell }

/** Low-frequency depth only. Keeps dark text backgrounds away from photos,
 * physical display insets and burn-in-prone artificial highlights. */
internal fun Modifier.referenceScene(s: ReferenceScene, nativeRoom: Boolean = true): Modifier {
    if (s == ReferenceScene.Room && nativeRoom) return drawWithCache {
        // Cool upper room, a localized ember field, and a quieter reading edge.
        // Both brushes are cached and resolution-independent. No photo/asset,
        // blur sampler, motion, or paint over authored wallpaper and previews.
        val w = size.width.coerceAtLeast(1f)
        val h = size.height.coerceAtLeast(1f)
        val dusk = Brush.verticalGradient(
            0f to Color(0xFF47393C), .13f to Color(0xFF725B5D),
            .28f to Color(0xFF685250), .4f to Color(0xFF59403E),
            .54f to Color(0xFF4D3430), .69f to Color(0xFF2B1D1F),
            .8f to Color(0xFF362728), .92f to Color(0xFF322425), 1f to MirrorArt.Bg,
            endY = h,
        )
        val ember = Brush.radialGradient(
            0f to Color(0x75DD6A31), .42f to Color(0x52DD6A31),
            .75f to Color(0x23DD6A31), 1f to Color(0x00DD6A31),
            center = Offset.Zero, radius = 1f,
        )
        onDrawBehind {
            drawRect(dusk)
            withTransform({
                translate(w * .77f, h * .49f)
                scale(w * .82f, h * .27f, pivot = Offset.Zero)
            }) {
                drawCircle(ember, radius = 1f, center = Offset.Zero)
            }
        }
    }
    return when (s) {
        ReferenceScene.Inbox -> drawWithCache {
            // Rose-brown chrome recedes before the signed rows, as in the inbox
            // reference. One cached native wash: never a photo, blur, or motion.
            val inboxDusk = Brush.verticalGradient(
                0f to Color(0xFF7A5B55),
                .10f to Color(0xFF654842),
                .23f to Color(0xFF4E372F),
                .38f to Color(0xFF302019),
                .62f to Color(0xFF170E0C),
                .81f to Color(0xFF100A0B),
                1f to Color(0xFF100C0E),
                endY = size.height.coerceAtLeast(1f),
            )
            onDrawBehind { drawRect(inboxDusk) }
        }
        ReferenceScene.Room -> mirrorGround(Color(0xFF302526), MirrorArt.Bg)
        ReferenceScene.Contact -> mirrorGround(Color(0xFF382D30), MirrorArt.Bg)
        ReferenceScene.Shell -> mirrorGround(Color(0xFF332827), MirrorArt.Bg)
    }
}

internal fun Modifier.mirrorGround(top: Color, base: Color): Modifier = drawWithCache {
    val verticalWash = Brush.verticalGradient(
        0f to top,
        .48f to androidx.compose.ui.graphics.lerp(top, base, .76f),
        1f to base,
        endY = size.height.coerceAtLeast(1f),
    )
    onDrawBehind { drawRect(verticalWash) }
}

/** Same transparent vector in the pack and the actual message. No tinted icon tile. */
@androidx.compose.runtime.Composable
internal fun ReferencePawStamp(modifier: Modifier) {
    androidx.compose.foundation.Image(
        painter=androidx.compose.ui.res.painterResource(app.pulse.android.R.drawable.chat_paw_stamp),
        contentDescription=null,modifier=modifier,contentScale=androidx.compose.ui.layout.ContentScale.Fit)
}

/** GLASS is the installed default and anchors the native measurements. Contrast mode may use
 * the compact chrome without changing or obscuring user media. */
@androidx.compose.runtime.Composable
internal fun referenceMaterialActive(): Boolean =
    app.pulse.ui.LocalPulseUiTheme.current == app.pulse.ui.PulseUiTheme.GLASS &&
        !app.pulse.ui.LocalPulseHighContrast.current
