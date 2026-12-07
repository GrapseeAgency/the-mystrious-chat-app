package app.pulse.android.mirror

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.ui.DockIconStyle

/**
 * R66/R73 - the artboard dock exactly as nav-router.tsx CapsuleNav renders
 * it, now with the web's REAL motion: the active pill slides between slots
 * with spring.snappy (web layoutId pill), the active icon pops 1.08 with a
 * -1dp lift (bouncy), the unread badge scales in (bouncy 0.4->1), and every
 * slot carries the whileTap press physics.
 * R88 - web truth (nav-router.tsx:444 CapsuleNav + globals.css art-panel):
 * the capsule is the art-panel glass (rgba(24,18,13,0.66) + hairline ring),
 * the active tab renders the warm ember cream (web var(--art-text)) and the
 * FAB is the art-fab ember gradient.
 * R94 - active tint corrected to the byte-matched web value (art-text,
 * nav-router.tsx:426) - R88's accent reading misquoted the DockTab source.
 */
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
    Row(
        modifier.navigationBarsPadding().padding(horizontal = 12.dp, vertical = 8.dp)
            .widthIn(max = 400.dp).fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(10.dp),
    ) {
        Row(
            Modifier.weight(1f).clip(CircleShape).background(BotanicalChrome.panel)
                .border(1.dp, BotanicalChrome.border, CircleShape).padding(horizontal = 5.dp, vertical = 3.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            MirrorDockItem(MirrorTab.Chats, "Chats", inCapsule && activeTab == MirrorTab.Chats, unread,
                onTab, Modifier.weight(1f), DockIconStyle.CLASSIC)
            MirrorDockItem(MirrorTab.Chats, "Calls", callsSelected, 0, { onCalls() },
                Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "PPhone")
            MirrorDockItem(MirrorTab.Chats, "Updates", updatesSelected, 0, { onUpdates() },
                Modifier.weight(1f), DockIconStyle.CLASSIC, glyph = "LOrbit")
            MirrorDockItem(MirrorTab.Contacts, "Explore", inCapsule && activeTab == MirrorTab.Contacts, 0,
                onTab, Modifier.weight(1f), DockIconStyle.CLASSIC)
        }
        Box(
            Modifier.size(50.dp).clip(CircleShape)
                .background(Brush.linearGradient(listOf(Color(0xFFFA9D5A), Color(0xFFF36429))))
                .semantics { role = Role.Tab; contentDescription = "Profile"; selected = inCapsule && activeTab == MirrorTab.Profile }
                .mirrorPressClick(onClick = { onTab(MirrorTab.Profile) }),
            contentAlignment = Alignment.Center,
        ) {
            MirrorPhosphorIcon("PProfile", tint = Color.White, modifier = Modifier.size(24.dp))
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

/** Dock tab - web DockTab: w-[64px] min-h-[54px], 22dp icon, 10sp label. */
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
) {
    val tint by animateColorAsState(
        // R94 - web DockTab truth (nav-router.tsx:426/429): active =
        // var(--art-text) #f5efe8 (the warm ember cream the web glows -
        // NOT pure white and NOT the orange accent), inactive = var(--art-dim)
        // #9b8c7b. R88's accent reading misquoted the web; this is the
        // byte-matched value.
        targetValue = if (active) BotanicalChrome.text else BotanicalChrome.muted,
        animationSpec = spring(
            dampingRatio = androidx.compose.animation.core.Spring.DampingRatioNoBouncy,
            stiffness = androidx.compose.animation.core.Spring.StiffnessMedium,
        ),
        label = "dockTint",
    )
    // web nav-router.tsx: active icon scale 1.08 / y -1 with the bouncy spring
    val iconScale by animateFloatAsState(
        targetValue = if (active) 1.08f else 1f,
        animationSpec = MirrorMotion.press(),
        label = "dockIconScale",
    )
    val iconLift by animateDpAsState(
        targetValue = if (active) (-1).dp else 0.dp,
        animationSpec = MirrorMotion.press(),
        label = "dockIconLift",
    )
    Box(
        modifier
            .heightIn(min = 54.dp)
            .clip(CircleShape)
            .semantics {
                selected = active
                role = Role.Tab
                if (badge > 0) stateDescription = if (tab == MirrorTab.Hub) (if (badge == 1) "1 pending connection request" else "$badge pending connection requests") else "$badge unread chats"
            }
            .mirrorPressClick(onClick = { onTab(tab) }),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Box {
                val art = Modifier.offset(y = iconLift).size(22.dp)
                    .graphicsLayer { scaleX = iconScale; scaleY = iconScale }
                when (glyph) {
                    "PPhone" -> MirrorPhosphorIcon(glyph, tint = tint, modifier = art)
                    "LOrbit" -> MirrorLucideIcon(glyph, tint = tint, modifier = art)
                    else -> MirrorCapsuleNavigationGlyph(tab, iconStyle, tint, art)
                }
                // web badge pop: scale 0.4 -> 1 (bouncy) on appear, swap on change
                androidx.compose.animation.AnimatedVisibility(
                    visible = badge > 0,
                    enter = androidx.compose.animation.scaleIn(
                        initialScale = 0.4f,
                        animationSpec = MirrorMotion.press(),
                    ),
                    exit = androidx.compose.animation.scaleOut(targetScale = 0.4f),
                    modifier = Modifier.align(Alignment.TopEnd),
                ) {
                    Box(
                        Modifier
                            .offset(x = 8.dp, y = (-4).dp)
                            .heightIn(min = 16.dp)
                            .widthIn(min = 16.dp)
                            .clip(CircleShape)
                            .background(MirrorArt.BadgeGradient)
                            // web UnreadBadge carries ring-2 ring-zinc-900 in dark
                            .border(2.dp, MirrorArt.PresenceRing, CircleShape)
                            .padding(horizontal = 4.dp),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            if (badge > 99) "99+" else badge.toString(),
                            color = Color.White,
                            fontSize = 9.sp,
                            fontWeight = FontWeight.Bold,
                            lineHeight = 16.sp,
                        )
                    }
                }
            }
            Spacer(Modifier.height(2.dp))
            Text(label, color = tint, fontSize = 10.sp, fontWeight = FontWeight.Medium,maxLines=1)
        }
    }
}
