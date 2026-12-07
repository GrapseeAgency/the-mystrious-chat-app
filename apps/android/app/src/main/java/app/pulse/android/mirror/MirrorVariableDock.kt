package app.pulse.android.mirror

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Notifications
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Place
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.protocol.PulseNavStyle
import app.pulse.ui.DockIconStyle

private data class DockDestination(val tab: MirrorTab, val glyph: String, val label: String)
private val destinations = listOf(
    DockDestination(MirrorTab.Chats, "LMessageCircle", "Home"),
    DockDestination(MirrorTab.Contacts, "LCompass", "Explore"),
    DockDestination(MirrorTab.Hub, "LBell", "Alerts"),
    DockDestination(MirrorTab.Profile, "LUserRound", "Profile"),
)

@Composable
internal fun MirrorNavigationGlyph(tab: MirrorTab, style: DockIconStyle, tint: androidx.compose.ui.graphics.Color,
                                  modifier: Modifier, description: String? = null) {
    val destination = destinations.first { it.tab == tab }
    if (style == DockIconStyle.SOLID) {
        Icon(when (tab) {
            MirrorTab.Chats -> Icons.Filled.Home
            MirrorTab.Contacts -> Icons.Filled.Place
            MirrorTab.Hub -> Icons.Filled.Notifications
            MirrorTab.Profile -> Icons.Filled.Person
        }, contentDescription = description, tint = tint, modifier = modifier)
    } else {
        MirrorLucideIcon(destination.glyph, tint = tint, modifier = modifier, description = description)
    }
}

internal val PulseNavStyle.inTopDock: Boolean
    get() = this == PulseNavStyle.FLOATING_TOP || this == PulseNavStyle.COMMAND_BAR

/** Distinct native layouts use the current shell actions, not cloned nav state. */
@Composable
internal fun MirrorVariableDock(
    style: PulseNavStyle,
    iconStyle: DockIconStyle,
    active: MirrorTab,
    unread: Int,
    sparks: Int,
    onTab: (MirrorTab) -> Unit,
    onCompose: () -> Unit,
    onSearch: () -> Unit,
    onSettings: () -> Unit,
    onCalls: () -> Unit,
    onUpdates: () -> Unit,
    modifier: Modifier = Modifier,
) {
    if (style == PulseNavStyle.CAPSULE) {
        MirrorDock(active, unread, onTab, onCalls, onUpdates = onUpdates, modifier = modifier)
        return
    }
    val current = destinations.first { it.tab == active }
    var expanded by remember(style, active) { mutableStateOf(false) }
    BackHandler(enabled = expanded) { expanded = false }

    fun switch(tab: MirrorTab) {
        expanded = false
        onTab(tab)
    }
    fun badge(tab: MirrorTab) = when (tab) {
        MirrorTab.Chats -> unread
        MirrorTab.Hub -> sparks
        else -> 0
    }
    val surface = BotanicalChrome.panel
    val frame = BotanicalChrome.border
    val reducedMotion = app.pulse.ui.LocalPulseReducedMotion.current
    if (style == PulseNavStyle.RAIL) {
        val railShape = RoundedCornerShape(22.dp)
        Column(modifier.statusBarsPadding().navigationBarsPadding().padding(start = 4.dp, end = 4.dp)
            .width(62.dp).clip(railShape).background(surface).border(1.dp, frame, railShape).padding(3.dp),
            horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(3.dp)) {
            destinations.forEach { item ->
                DockTarget(item, iconStyle, active == item.tab, badge(item.tab), showLabel = false, modifier = Modifier.fillMaxWidth()) { switch(item.tab) }
            }
            DockAction("LPlus", "New chat", onCompose)
        }
        return
    }
    if (style == PulseNavStyle.ISLAND || style == PulseNavStyle.RADIAL || style == PulseNavStyle.GESTURE) {
        val radial = style == PulseNavStyle.RADIAL
        val gesture = style == PulseNavStyle.GESTURE
        val shape = RoundedCornerShape(if (gesture) 24.dp else 34.dp)
        Column(modifier.navigationBarsPadding().padding(8.dp).widthIn(max = 410.dp),
            horizontalAlignment = Alignment.CenterHorizontally) {
            if (expanded) {
                Row(Modifier.fillMaxWidth().padding(bottom = 6.dp).clip(shape).background(surface)
                    .border(1.dp, frame, shape).padding(5.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly, verticalAlignment = Alignment.CenterVertically) {
                    destinations.forEachIndexed { index, item ->
                        DockTarget(item, iconStyle, active == item.tab, badge(item.tab),
                            showLabel = true,
                            modifier = Modifier.weight(1f).offset(y = if (radial && !reducedMotion && index in 1..2) (-3).dp else 0.dp),
                        ) { switch(item.tab) }
                    }
                }
            }
            val swipe = if (!gesture) Modifier else Modifier.pointerInput(active, reducedMotion) {
                var x = 0f
                detectHorizontalDragGestures(
                    onDragStart = { x = 0f },
                    onHorizontalDrag = { change, delta -> x += delta; change.consume() },
                    onDragEnd = {
                        if (kotlin.math.abs(x) >= 42.dp.toPx()) {
                            val index = destinations.indexOf(current)
                            val next = (index + if (x > 0f) -1 else 1).coerceIn(0, destinations.lastIndex)
                            if (next != index) switch(destinations[next].tab)
                        }
                    },
                )
            }
            Row(Modifier.clip(shape).background(surface).border(1.dp, frame, shape).then(swipe)
                .padding(horizontal = 5.dp),
                verticalAlignment = Alignment.CenterVertically) {
                DockAction(if (expanded) "LX" else if (radial) "LCircleEllipsis" else current.glyph,
                    if (expanded) "Close navigation" else "Open navigation", { expanded = !expanded },
                    visibleLabel = if (gesture) null else if (expanded) "Close" else if (radial) "Navigate" else current.label)
                DockAction("LPlus", "New chat", onCompose)
            }
        }
        return
    }

    val atTop = style.inTopDock
    val flat = style == PulseNavStyle.BOTTOM_BAR
    val floating = style == PulseNavStyle.FLOATING_DOCK || style == PulseNavStyle.FLOATING_TAB_BAR
    val pill = style == PulseNavStyle.PILL || style == PulseNavStyle.FLOATING_TOP
    val command = style == PulseNavStyle.COMMAND_BAR
    val iconsOnly = style == PulseNavStyle.FLOATING_DOCK || command
    val contextual = style == PulseNavStyle.CONTEXTUAL_DOCK
    val shape = when {
        flat -> RoundedCornerShape(0.dp)
        pill -> RoundedCornerShape(30.dp)
        floating -> RoundedCornerShape(24.dp)
        else -> RoundedCornerShape(18.dp)
    }
    val insets = if (atTop) Modifier.statusBarsPadding() else Modifier.navigationBarsPadding()
    val sizing = if (flat) Modifier.fillMaxWidth() else Modifier.padding(horizontal = 8.dp, vertical = if (floating) 8.dp else 5.dp)
        .widthIn(max = 480.dp).fillMaxWidth()
    val depth = if (floating) Modifier.shadow(8.dp, shape) else Modifier
    Row(modifier.then(insets).then(sizing).then(depth).clip(shape).background(surface)
        .border(1.dp, frame, shape).padding(4.dp), verticalAlignment = Alignment.CenterVertically) {
        destinations.forEach { d ->
            DockTarget(d, iconStyle, active == d.tab, badge(d.tab), showLabel = !iconsOnly,
                modifier = Modifier.weight(1f).offset(y = if (floating && active == d.tab && !reducedMotion) (-3).dp else 0.dp),
                segmented = pill || style == PulseNavStyle.TAB_BAR, bigIcon = style == PulseNavStyle.FLOATING_DOCK && d.tab == active,
            ) { switch(d.tab) }
        }
        if (command) {
            DockAction("LSearch", "Search chats", onSearch)
            DockAction("LSettings", "Settings", onSettings)
        } else if (contextual) {
            when (active) {
                MirrorTab.Chats -> DockAction("LPlus", "New chat", onCompose)
                MirrorTab.Contacts -> DockAction("LSearch", "Search chats", onSearch)
                MirrorTab.Hub -> DockAction("LPhone", "Calls", onCalls)
                MirrorTab.Profile -> DockAction("LSettings", "Settings", onSettings)
            }
        } else {
            DockAction("LPlus", "New chat", onCompose)
        }
    }
}

@Composable
private fun DockTarget(
    destination: DockDestination,
    iconStyle: DockIconStyle,
    active: Boolean,
    badge: Int,
    showLabel: Boolean,
    modifier: Modifier,
    segmented: Boolean = false,
    bigIcon: Boolean = false,
    action: () -> Unit,
) {
    val shape = RoundedCornerShape(if (segmented) 26.dp else 13.dp)
    val tint = if (active) BotanicalChrome.accent else BotanicalChrome.muted
    Column(modifier.heightIn(min = 48.dp).clip(shape)
        .background(if (active) BotanicalChrome.selectionLow else androidx.compose.ui.graphics.Color.Transparent)
        .semantics {
            role = Role.Tab
            selected = active
            if (badge > 0) stateDescription = if (destination.tab == MirrorTab.Hub) (if (badge == 1) "1 pending connection request" else "$badge pending connection requests") else "$badge unread chats"
        }
        .mirrorPressClick(onClick = action).padding(vertical = 3.dp),
        verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
        Box {
            MirrorNavigationGlyph(destination.tab, iconStyle, tint, modifier = Modifier.size(if (bigIcon) 25.dp else 20.dp),
                description = if (showLabel) null else destination.label)
            if (badge > 0) {
                Text(if (badge > 99) "99+" else badge.toString(),
                    modifier = Modifier.align(Alignment.TopEnd).offset(x = 7.dp, y = (-3).dp)
                        .background(BotanicalChrome.accent, CircleShape).padding(horizontal = 2.dp),
                    color = app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent),
                    fontSize = 8.sp, fontWeight = FontWeight.Bold)
            }
        }
        if (showLabel) Text(destination.label, color = tint, maxLines = 1, overflow = TextOverflow.Ellipsis, fontSize = 10.sp)
    }
}

@Composable
private fun DockAction(glyph: String, label: String, action: () -> Unit, visibleLabel: String? = null) {
    Row(Modifier.heightIn(min = 48.dp).widthIn(min = 48.dp).clip(CircleShape)
        .semantics { role = Role.Button }.mirrorPressClick(onClick = action).padding(horizontal = 7.dp),
        horizontalArrangement = Arrangement.Center,
        verticalAlignment = Alignment.CenterVertically) {
        MirrorLucideIcon(glyph, tint = BotanicalChrome.accent, modifier = Modifier.size(20.dp), description = if (visibleLabel == null) label else null)
        if (visibleLabel != null) Text(visibleLabel, color = BotanicalChrome.text, fontSize = 11.sp,
            modifier = Modifier.padding(start = 4.dp))
    }
}
