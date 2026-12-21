package app.pulse.android.mirror

import androidx.compose.animation.animateColorAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import app.pulse.ui.DockIconStyle

private const val DockFrameReferenceDp = 334f // 263 capsule + 9 separation + 62 plus
private const val DockFrameSafeDp = 256f // five 48dp targets, rail lining and seam

internal data class MirrorDockInkFrame(
    val widthDp: Float,
    val profileDp: Float,
    val gapDp: Float,
    val scroll: Boolean,
    val profileInkDp: Float,
)

/** Optics adapt smoothly to real safe width; there is no font-driven silhouette switch. */
internal fun mirrorDockInkFrame(safeWidthDp: Float, opticalRatio: Float = 1f): MirrorDockInkFrame {
    val optics = opticalRatio.takeIf { it.isFinite() && it > 0f } ?: 1f
    val lining = 3f * optics
    val floor = 5f * 48f + (DockFrameSafeDp - 5f * 48f) * optics
    val referenceWidth = maxOf(floor, DockFrameReferenceDp * optics)
    val available = if (safeWidthDp.isFinite()) safeWidthDp.coerceAtLeast(0f) else referenceWidth
    val width = available.coerceIn(floor, referenceWidth)
    val fit = width / referenceWidth
    val gap = 9f * optics * fit
    val rawPortraitInk = maxOf(48f, 62f * fit) * optics
    val spare = width - 4f * 48f - 2f * lining - gap
    val portraitTarget = rawPortraitInk.coerceAtLeast(48f).coerceAtMost(spare.coerceAtLeast(48f))
    return MirrorDockInkFrame(width, portraitTarget, gap, available < floor, minOf(portraitTarget, rawPortraitInk))
}

@Composable
internal fun MirrorDock(
    activeTab: MirrorTab,
    unread: Int,
    onTab: (MirrorTab) -> Unit,
    onCalls: () -> Unit,
    onUpdates: () -> Unit,
    callsSelected: Boolean = false,
    updatesSelected: Boolean = false,
    modifier: Modifier = Modifier,
) {
    val inCapsule = !callsSelected && !updatesSelected
    val onProfile = inCapsule && activeTab == MirrorTab.Profile
    val reference = referenceMaterialActive()
    val surface = if (reference) Color(0xF3292525) else BotanicalChrome.sheet
    val dockShape = RoundedCornerShape(authoredChromeDp(if (reference) 23f else 20f))
    val capsulePaintHeight = authoredChromeDp(58f)
    val opticalRatio = authoredChromeDp(1f).value
    val highContrast = app.pulse.ui.LocalPulseHighContrast.current
    val profileShape = if (reference) CircleShape else RoundedCornerShape(authoredChromeDp(18f))
    BoxWithConstraints(
        modifier.windowInsetsPadding(mirrorViewportBars().only(WindowInsetsSides.Bottom))
            .fillMaxWidth().padding(horizontal = authoredChromeDp(8f), vertical = authoredChromeDp(6f)),
        contentAlignment = Alignment.Center,
    ) {
        val frame = mirrorDockInkFrame(maxWidth.value, opticalRatio)
        val overflow = rememberScrollState()
        Row(
            Modifier.then(if (frame.scroll) Modifier.horizontalScroll(overflow) else Modifier)
                .width(frame.widthDp.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(frame.gapDp.dp),
        ) {
            Box(Modifier.weight(1f), contentAlignment = Alignment.Center) {
                Box(
                    Modifier.fillMaxWidth().height(capsulePaintHeight).clip(dockShape).background(surface)
                        .then(if (highContrast) Modifier.border(authoredChromeDp(1f), BotanicalChrome.border, dockShape) else Modifier),
                )
                Row(
                    Modifier.fillMaxWidth().padding(authoredChromeDp(3f)),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                MirrorDockItem(MirrorTab.Chats, "Instant Chat", inCapsule && activeTab == MirrorTab.Chats, unread,
                    onTab, Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "LInstantChat",
                    visibleLabel = "Chat")
                MirrorDockItem(MirrorTab.Chats, "Call", callsSelected, 0, { onCalls() },
                    Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "LPhone")
                MirrorDockItem(MirrorTab.Chats, "Updates", updatesSelected, 0, { onUpdates() },
                    Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "LUpdateHalo")
                MirrorDockItem(MirrorTab.Contacts, "Explore", inCapsule && activeTab == MirrorTab.Contacts, 0,
                    onTab, Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "LCompass")
                }
            }
            Box(
                Modifier.size(frame.profileDp.dp)
                    .semantics { role = Role.Tab; contentDescription = "Profile"; selected = onProfile }
                    .mirrorPressClick(onClick = { onTab(MirrorTab.Profile) }),
                contentAlignment = Alignment.Center,
            ) {
                Box(Modifier.size(frame.profileInkDp.dp).clip(profileShape)
                    .background(if (onProfile) {
                        if (reference) Color(0xFFF0E7E4) else BotanicalChrome.accent
                    } else surface)
                    .then(if (highContrast) Modifier.border(authoredChromeDp(1f), BotanicalChrome.border, profileShape) else Modifier))

                MirrorLucideIcon("LPlus", tint = if (onProfile && reference) Color(0xFF2C2526)
                    else if (onProfile) BotanicalChrome.selectedInk else BotanicalChrome.text,
                    modifier = Modifier.size(authoredChromeDp(24f)))
            }
        }
    }
}

@Composable
internal fun MirrorCapsuleNavigationGlyph(tab: MirrorTab, style: DockIconStyle, tint: Color, modifier: Modifier) {
    if (style == DockIconStyle.CLASSIC) {
        val glyph = when (tab) {
            MirrorTab.Chats -> "PChats"
            MirrorTab.Contacts -> "PContacts"
            MirrorTab.Hub -> "PBellRinging"
            MirrorTab.Profile -> "PProfile"
        }
        MirrorPhosphorIcon(glyph, tint = tint, modifier = modifier)
    } else {
        MirrorNavigationGlyph(tab, style, tint, modifier)
    }
}

@Composable
private fun MirrorDockItem(
    tab: MirrorTab,
    label: String,
    active: Boolean,
    badge: Int,
    onTab: (MirrorTab) -> Unit,
    modifier:Modifier=Modifier,
    iconStyle: DockIconStyle,
    glyph: String? = null,
    visibleLabel: String = label,
) {
    val still = app.pulse.ui.LocalPulseReducedMotion.current
    val reference = referenceMaterialActive()
    val tint by animateColorAsState(
        targetValue = if (active) {
            if (reference) Color(0xFFF0E7E4) else BotanicalChrome.accent
        } else BotanicalChrome.muted,
        animationSpec = if (still) androidx.compose.animation.core.snap() else androidx.compose.animation.core.tween(140),
        label = "dockTint",
    )
    val activeFloor = when {
        !active -> Color.Transparent
        reference -> Color(0x12FFF1E9)
        else -> BotanicalChrome.selectionLow
    }
    val tabPaint = authoredChromeDp(52f)
    Box(
        modifier
            .widthIn(min = 48.dp)
            .height(maxOf(48.dp, tabPaint))
            .semantics {
                selected = active
                role = Role.Tab
                contentDescription = label
                if (badge > 0) stateDescription = if (tab == MirrorTab.Hub) (if (badge == 1) "1 pending connection request" else "$badge pending connection requests") else "$badge unread chats"
            }
            .mirrorPressClick(onClick = { onTab(tab) }),
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.fillMaxWidth().height(tabPaint).clip(RoundedCornerShape(authoredChromeDp(15f))).background(activeFloor))
        Column(Modifier.padding(horizontal = authoredChromeDp(2f), vertical = authoredChromeDp(5f)),
            horizontalAlignment = Alignment.CenterHorizontally) {
            Box {
                val art = Modifier.size(authoredChromeDp(21f))
                when (glyph) {
                    "LInstantChat" -> MirrorLucideIcon(glyph, tint = tint, modifier = art, strokeWidth = 1.6f, filled = active)
                    "LPhone", "LUpdateHalo", "LCompass" -> MirrorLucideIcon(glyph, tint=tint, modifier=art, strokeWidth=1.6f)
                    else -> MirrorCapsuleNavigationGlyph(tab, iconStyle, tint, art)
                }
                if (badge > 0) {
                    Box(Modifier.align(Alignment.TopEnd).offset(x = authoredChromeDp(2f), y = authoredChromeDp(-1f))
                        .size(authoredChromeDp(7f)).clip(CircleShape)
                        .background(if (reference) Color(0xFFF3756F) else BotanicalChrome.accent))
                }
            }
            Spacer(Modifier.height(authoredChromeDp(2f)))
            Text(visibleLabel, color = tint, fontSize = authoredChromeSp(10f), lineHeight = authoredChromeSp(12f),
                fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                textAlign = androidx.compose.ui.text.style.TextAlign.Center, softWrap = false, maxLines = 1,
                overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis, modifier = Modifier.clearAndSetSemantics {})
        }
    }
}
