package app.pulse.android.mirror

import androidx.compose.foundation.background
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

/** Shared layout contract for native surfaces; system bars are always real. */
internal object ReferenceMeasure {
    val storyWidth = 60.dp
    val storyHeight = 72.dp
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
        // One cached field, relative to the visible room. No bitmap, blur
        // sampler, motion, or paint over authored wallpaper and previews.
        val dusk = Brush.linearGradient(
            0f to Color(0xFF3A2F30), .26f to Color(0xFF69554F),
            .47f to Color(0xFF71554B), .71f to Color(0xFF39292A), 1f to MirrorArt.Bg,
            start = androidx.compose.ui.geometry.Offset.Zero,
            end = androidx.compose.ui.geometry.Offset(size.width.coerceAtLeast(1f), size.height.coerceAtLeast(1f)),
        )
        onDrawBehind { drawRect(dusk) }
    }
    val top = when (s) {
        ReferenceScene.Inbox -> Color(0xFF352A2B)
        ReferenceScene.Room -> Color(0xFF302526)
        ReferenceScene.Contact -> Color(0xFF382D30)
        ReferenceScene.Shell -> Color(0xFF332827)
    }
    return mirrorGround(top, MirrorArt.Bg)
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
