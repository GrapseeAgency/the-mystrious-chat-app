package app.pulse.android.mirror

import kotlin.math.ceil

/** The dock does not exist in the room. Its text area is sized against the room’s
 * own already-inset viewport, not device orientation or screenHeightDp alone. */
internal data class RoomViewportPlan(
    val maxDraftHeightDp: Float,
    val shelfPaddingDp: Int = 5,
)

internal fun roomViewportPlan(
    availableDp: Float,
    lineDp: Float,
): RoomViewportPlan {
    val actualLine = if (lineDp.isFinite()) lineDp.coerceIn(12f, 100f) else 21f
    val oneLine = (16f + actualLine).coerceIn(48f, 72f)
    val naturalCap = maxOf(oneLine, 16f + 5f * actualLine)
    if (!availableDp.isFinite()) return RoomViewportPlan(naturalCap)
    // The draft gets only a share of additional height, so growth never
    // consumes more room than the window gained. Below the reserve use the
    // same one-line footprint (at least 48dp) and let the native field scroll.
    val extra = ((availableDp - 208f) * .63f).coerceAtLeast(0f)
    return RoomViewportPlan(minOf(naturalCap, oneLine + extra))
}

internal fun roomHeaderUsesStack(inlineDp: Float, desiredDp: Float, oneLinePreferred: Boolean): Boolean =
    inlineDp < desiredDp && !(oneLinePreferred && inlineDp >= 76f)

internal fun roomComposerUsesStack(inlineDp: Float, desiredDp: Float, oneRailPreferred: Boolean): Boolean =
    inlineDp < desiredDp && !(oneRailPreferred && inlineDp >= 74f)

internal fun dockFirstMeasureBudgetDp(actualTwelveSpDp: Float, safeBottomDp: Float): Float {
    val line = if (actualTwelveSpDp.isFinite()) actualTwelveSpDp.coerceAtLeast(0f) else 24f
    val system = if (safeBottomDp.isFinite()) safeBottomDp.coerceAtLeast(0f) else 0f
    // 21dp glyph + 2 gap + 10 vertical control padding + two actual type
    // lines + 6 rail padding + 12 outer padding + 6 rounding/font slack.
    return maxOf(76f, ceil(57f + 2 * line)) + system
}

internal fun mirrorDockIsVisible(roomOpen: Boolean, inboxSearchActive: Boolean, imeOpen: Boolean): Boolean =
    !roomOpen && !inboxSearchActive && !imeOpen
