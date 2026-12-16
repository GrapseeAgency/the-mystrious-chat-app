package app.pulse.android.mirror

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.unit.dp
import app.pulse.ui.media.paintChatPaper
import app.pulse.ui.media.RoomPaperArt
import app.pulse.ui.media.rememberRoomPaperArt

/** The room and its preview both paint the owner's current paper and tint. */
internal data class MirrorRoomWash(val top: Color, val bottom: Color, val paper: String?,
                                   val illustration: RoomPaperArt? = null, val quiet: Boolean = false)

internal fun mirrorRoomWash(wallpaper: String?, tint: String?, neutral: Color): MirrorRoomWash {
    val glowTop = when {
        tint == "emerald" -> Color(0x2B10B981)
        tint == "rose" -> Color(0x29F43F5E)
        tint == "amber" -> Color(0x29F59E0B)
        tint == "violet" -> Color(0x2B8B5CF6)
        tint == "teal" -> Color(0x2914B8A6)
        wallpaper == "aurora" -> Color(0x1FF59E0B)
        wallpaper == "dusk" -> Color(0x1AF59E0B)
        wallpaper == "forest" -> Color(0x21059669)
        wallpaper == "mono" -> Color.Transparent
        else -> neutral.copy(alpha = 0.055f)
    }
    val glowBottom = when (wallpaper) {
        "aurora" -> Color(0x178B5CF6)
        "dusk" -> Color(0x17F43F5E)
        "forest" -> Color(0x1284CC16)
        "mono" -> Color.Transparent
        else -> Color.Transparent
    }
    return MirrorRoomWash(glowTop, glowBottom, wallpaper)
}

@androidx.compose.runtime.Composable
internal fun illustratedRoomWash(paper: String?, tint: String?, neutral: Color): MirrorRoomWash {
    val paint = mirrorRoomWash(paper, tint, neutral)
    if (app.pulse.ui.LocalPulseHighContrast.current) return paint.copy(quiet = true)
    return paint.copy(illustration = rememberRoomPaperArt(paper, tint))
}

internal fun DrawScope.drawMirrorRoomWash(paint: MirrorRoomWash, showGrid: Boolean = true) {
    val w = size.width
    val h = size.height
    // top glow: the themed color (R87) - default radial-gradient(ellipse 90% 34% at 50% -8%, rgba(245,158,11,0.055), transparent 62%)
    sceneGlow(
        core = paint.top,
        cx = w / 2f,
        cy = -0.08f * h,
        rx = 0.90f * w,
        ry = 0.34f * h,
        fadeStop = 0.62f,
    )
    // bottom glow: the themed color (R87) - default radial-gradient(ellipse 110% 40% at 50% 110%, rgba(20,184,166,0.04), transparent 62%)
    sceneGlow(
        core = paint.bottom,
        cx = w / 2f,
        cy = 1.10f * h,
        rx = 1.10f * w,
        ry = 0.40f * h,
        fadeStop = 0.62f,
    )
    if (paint.quiet) return
    if (paint.paper == "aurora" || paint.paper == "forest" || paint.paper == "dusk") {
        paintChatPaper(paint.paper, paint.illustration)
        return
    }
    if (!showGrid) return
    // dot grid: radial-gradient(circle, rgba(255,255,255,0.055) 1px, transparent 1px) @ 16px
    val step = 16.dp.toPx()
    var gx = step / 2f
    while (gx < w) {
        var gy = step / 2f
        while (gy < h) {
            drawCircle(color = Color(0x0EFFFFFF), radius = 1f, center = Offset(gx, gy))
            gy += step
        }
        gx += step
    }
}
