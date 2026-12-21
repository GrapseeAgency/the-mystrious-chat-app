package app.pulse.android.mirror

// R70-a - the web's full-screen "Group info" / "Chat info" page
// (src/components/chat/room-info-page.tsx + room-member-add.tsx +
// automations-sheet.tsx + conv-theme-picker.tsx + safety-sheet.tsx),
// rebuilt 1:1 as native Compose over the REAL PulseRepository gateway:
//   - hero by room type (group photo upload chain / DM avatar + presence),
//     honest quick-stats over the loaded message window, action rows
//     (mute presets, disappearing TTL stops, screen security x2, slow mode
//     presets, chat streak, chat theme picker, invite link, add members,
//     manage group, leave channel with last-admin guard),
//   - Automations section (rows + enable switch + delete + create/edit
//     bottom sheets on the real /automations contract),
//   - DM Encryption section + safety-number sheet (verify / unverify),
//   - Members / Subscribers section with roles, two-tap confirms and the
//     add-members glass sub-view.
// All copy is verbatim web truth (hyphens and middots included); every
// repository call rides Dispatchers.IO and UI state flips on Main.

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.core.animateFloat
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.TextButton
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import app.pulse.ui.media.IllustratedPaper
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.paneTitle
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.MeasureResult
import androidx.compose.ui.layout.SubcomposeLayout
import androidx.compose.ui.layout.SubcomposeMeasureScope
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.core.PulseEndpoints
import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.Automation
import app.pulse.domain.sync.RoomControlGate
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.ConvThemeReview
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.GroupMeta
import app.pulse.domain.model.Message
import app.pulse.domain.model.SafetyState
import app.pulse.domain.model.User
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.WirePulsePrefs
import coil.compose.AsyncImage
import java.time.Instant
import java.time.ZoneId
import java.time.ZonedDateTime
import java.time.format.DateTimeFormatter
import java.util.Locale
import kotlin.math.max
import kotlin.math.round
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

// Private ink for this page - MirrorArt carries the shared artboard tokens.
private object InfoInk {
    val Glass = Color(0x14FFFFFF) // glass-deep card fill
    val GlassTile = Color(0x0FFFFFFF) // inner tile fill (MirrorArt.Chip)
    val Press = Color(0x12FFFFFF) // white 7% press tint
    val AmberSoft = Color(0x1AFFB86B) // amber 10% pill fill
    val AmberPress = Color(0x26FFB86B) // amber 15% pressed chip
    val Rose = Color(0xFFF8717B) // rose-400 - lost streak + armed copy
    val RoseStrong = Color(0xFFF43F5E) // rose-500 - armed fills
    val Rose10 = Color(0x1AF43F5E) // rose-500/10 armed row fill
    val Rose15 = Color(0x26F43F5E) // rose-500/15 armed pill fill
    val FieldBorder = Color(0x17FFFFFF) // input border white/9
}

private data class InfoSharedHistory(
    val photos: List<Message>,
    val linkedMessages: Int,
    val visibleMessages: Int,
)

private val INFO_LINK_REGEX = Regex("https?://", RegexOption.IGNORE_CASE)

// en-US list stamp truth (web formatListStamp): today "HH:mm", "Yesterday", "Sep 7".
private val INFO_HM: DateTimeFormatter =
    DateTimeFormatter.ofPattern("HH:mm", Locale.US).withZone(ZoneId.systemDefault())
private val INFO_DAY_MONTH: DateTimeFormatter =
    DateTimeFormatter.ofPattern("MMM d", Locale.US).withZone(ZoneId.systemDefault())

private fun infoListStamp(iso: String?): String {
    val instant = MirrorRoomInstant(iso ?: "") ?: return ""
    val whenAt = instant.atZone(ZoneId.systemDefault())
    val today = ZonedDateTime.now().toLocalDate()
    return when (whenAt.toLocalDate()) {
        today -> INFO_HM.format(whenAt)
        today.minusDays(1) -> "Yesterday"
        else -> INFO_DAY_MONTH.format(whenAt)
    }
}

/** Web ttlLabel: Off / 24h / 7d / 30d / Nd. */
private fun infoTtlLabel(ttlSeconds: Int): String = when {
    ttlSeconds <= 0 -> "Off"
    ttlSeconds == 86_400 -> "24h"
    ttlSeconds == 604_800 -> "7d"
    ttlSeconds == 2_592_000 -> "30d"
    else -> "${max(1, round(ttlSeconds / 86_400.0).toInt())}d"
}

/** Web ttlLong: 24 hours / 7 days / 30 days / N days. */
private fun infoTtlLong(ttlSeconds: Int): String = when {
    ttlSeconds == 86_400 -> "24 hours"
    ttlSeconds == 604_800 -> "7 days"
    ttlSeconds == 2_592_000 -> "30 days"
    else -> "${max(1, round(ttlSeconds / 86_400.0).toInt())} days"
}

/** Web SLOW_PRESETS - the EXACT ladder the slow-mode API accepts (seconds). */
private data class InfoSlowPreset(val seconds: Int, val label: String, val long: String)

private val INFO_SLOW_PRESETS: List<InfoSlowPreset> = listOf(
    InfoSlowPreset(0, "Off", "Off"),
    InfoSlowPreset(5, "5s", "5 seconds"),
    InfoSlowPreset(10, "10s", "10 seconds"),
    InfoSlowPreset(30, "30s", "30 seconds"),
    InfoSlowPreset(60, "1m", "1 minute"),
    InfoSlowPreset(300, "5m", "5 minutes"),
)

private fun infoSlowLabel(seconds: Int): String =
    INFO_SLOW_PRESETS.firstOrNull { it.seconds == seconds }?.label ?: "${seconds}s"

private fun infoSlowLong(seconds: Int): String =
    INFO_SLOW_PRESETS.firstOrNull { it.seconds == seconds }?.long ?: "${seconds}s"

// Web conv-theme.ts wallpaper tokens + presentation labels.
private val INFO_WALLPAPERS = ConvTheme.WALLPAPERS

private fun infoWallpaperLabel(token: String?): String = when (token) {
    "none" -> "None"
    "aurora" -> "Aurora"
    "dusk" -> "Dusk"
    "forest" -> "Forest"
    "mono" -> "Mono"
    null -> "None" // matches the room when no global choice was saved
    else -> token
}

private val INFO_TINTS: List<String> = ConvTheme.TINTS

private fun infoTintLabel(token: String): String = when (token) {
    "emerald" -> "Emerald"
    "rose" -> "Rose"
    "amber" -> "Amber"
    "violet" -> "Violet"
    "teal" -> "Teal"
    else -> token
}

// Shared private chrome =======================================================

/** A single resting surface groups related contact controls. */
@Composable
private fun InfoGlassCard(
    modifier: Modifier = Modifier,
    cornerRadius: Dp = 18.dp,
    content: @Composable ColumnScope.() -> Unit,
) {
    Column(
        modifier
            .clip(RoundedCornerShape(cornerRadius))
            .background(BotanicalChrome.groupSurface)
            .then(if (app.pulse.ui.LocalPulseHighContrast.current)
                Modifier.border(1.dp, BotanicalChrome.border, RoundedCornerShape(cornerRadius)) else Modifier),
        content = content,
    )
}

/** 10sp bold uppercase faint section label with the web's wide tracking. */
@Composable
private fun InfoSectionLabel(text: String, modifier: Modifier = Modifier) {
    Text(
        text,
        color = BotanicalChrome.faint,
        fontSize = 12.sp,
        lineHeight = 16.sp,
        fontWeight = FontWeight.SemiBold,
        letterSpacing = .45.sp,
        modifier = modifier.semantics { heading() },
    )
}

/** Actual pending state, not artificial rows mistaken for members or content. */
@Composable
private fun InfoPendingNotice(label: String, unavailable: Boolean = false) {
    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(horizontal = 6.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
        if (unavailable)
            MirrorLucideIcon("LTriangleAlert", tint = BotanicalChrome.muted, modifier = Modifier.size(17.dp))
        else InfoSpinner(BotanicalChrome.accent, Modifier.size(17.dp))
        Text(label, color = BotanicalChrome.muted, fontSize = 13.sp)
    }
}

@Composable
private fun InfoSpinner(tint: Color, modifier: Modifier = Modifier) {
    val move = app.pulse.ui.LocalPulseAmbientMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val angle = if (move) {
        val transition = androidx.compose.animation.core.rememberInfiniteTransition(label = "roomInfoPending")
        transition.animateFloat(initialValue = 0f, targetValue = 360f,
            animationSpec = androidx.compose.animation.core.infiniteRepeatable(
                animation = androidx.compose.animation.core.tween(durationMillis = 1200, easing = androidx.compose.animation.core.LinearEasing)),
            label = "roomInfoIndicator").value
    } else 0f
    MirrorLucideIcon("LLoaderCircle", tint = tint, modifier = modifier.graphicsLayer { rotationZ = angle }.semantics {
        progressBarRangeInfo = ProgressBarRangeInfo.Indeterminate
    })
}

private fun Modifier.graphicsLayerRotation(angle: Float): Modifier =
    this.graphicsLayer { rotationZ = angle }

/** Static state pill (Off / 24h / 30d / On / Off) - amber when active. */
@Composable
private fun InfoStatePill(text: String, amber: Boolean) {
    Box(
        Modifier
            .clip(CircleShape)
            .background(if (amber) BotanicalChrome.control(InfoInk.AmberSoft, 0x2DF2AAC8, 0x2DB7D6C6) else BotanicalChrome.field)
            .padding(horizontal = 8.dp, vertical = 3.dp),
    ) {
        Text(text, color = if (amber) BotanicalChrome.accent else BotanicalChrome.muted, fontSize = 10.sp, fontWeight = FontWeight.Bold)
    }
}

/** 28dp glass chip (mute presets / unmute / customize). */
@Composable
private fun InfoGlassChip(
    text: String,
    enabled: Boolean = true,
    amber: Boolean = false,
    selectedOption: Boolean? = null,
    onClick: () -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(13.dp)
    Box(
        Modifier
            .heightIn(min = 48.dp)
            .clip(shape)
            .background(
                when {
                    !enabled -> BotanicalChrome.field
                    amber -> BotanicalChrome.control(InfoInk.AmberSoft, 0x2DF2AAC8, 0x2DB7D6C6)
                    pressed -> BotanicalChrome.control(InfoInk.AmberPress, 0x42F2AAC8, 0x42B7D6C6)
                    else -> BotanicalChrome.field
                },
            )
            .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
            .then(if (selectedOption != null) Modifier.selectable(selected = selectedOption, interactionSource = interaction,
                indication = null, role = Role.RadioButton, enabled = enabled, onClick = onClick)
            else Modifier.clickable(interactionSource = interaction, indication = null, enabled = enabled, role = Role.Button, onClick = onClick))
            .padding(horizontal = 12.dp, vertical = 7.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text,
            color = if (!enabled) BotanicalChrome.muted else if (amber || pressed) BotanicalChrome.accent else BotanicalChrome.text,
            fontSize = 13.sp, lineHeight = 17.sp,
            fontWeight = FontWeight.Medium,
        )
    }
}

/** Actions-card row: 16dp inner corners, 56dp min, white 7% press tint. */
@Composable
private fun InfoPressableRow(
    onClick: (() -> Unit)? = null,
    modifier: Modifier = Modifier,
    idleBackground: Color = Color.Transparent,
    content: @Composable RowScope.() -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        modifier
            .clip(RoundedCornerShape(16.dp))
            .then(
                if (onClick != null) {
                    Modifier.clickable(interactionSource = interaction, indication = null, role = Role.Button, onClick = onClick)
                } else {
                    Modifier
                },
            )
            .background(if (pressed && onClick != null) InfoInk.Press else idleBackground)
            .heightIn(min = 56.dp)
            .padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        content = content,
    )
}

private data class InfoSheetGutters(val start: Dp, val end: Dp, val title: Dp)

private fun infoSheetGutters(widthPx: Int, density: Density): InfoSheetGutters = with(density) {
    val spare = (widthPx - 48.dp.roundToPx()).coerceAtLeast(0)
    val start = minOf(14.dp.roundToPx(), spare / 2)
    val end = minOf(10.dp.roundToPx(), spare - start)
    val title = minOf(4.dp.roundToPx(), spare - start - end)
    InfoSheetGutters(start.toDp(), end.toDp(), title.toDp())
}

private enum class InfoSheetSlot { Title, Body }

private fun SubcomposeMeasureScope.measureInfoSheet(
    bounds: Constraints,
    title: @Composable () -> Unit,
    body: @Composable (Boolean) -> Unit,
): MeasureResult {
    val width = bounds.maxWidth
    val height = bounds.maxHeight
    val topGap = 5.dp.roundToPx()
    val minimumBody = 48.dp.roundToPx()
    val naturalTitle = subcompose(InfoSheetSlot.Title, title).single()
        .measure(Constraints(maxWidth = width))
    val pinTitle = naturalTitle.height + topGap + minimumBody <= height
    val bodyStart = if (pinTitle) naturalTitle.height + topGap else 0
    val scroller = subcompose(InfoSheetSlot.Body) { body(!pinTitle) }.single()
        .measure(Constraints(maxWidth = width, maxHeight = height - bodyStart))
    val usedHeight = bodyStart + scroller.height
    return layout(width, usedHeight.coerceIn(bounds.minHeight, height)) {
        if (pinTitle) naturalTitle.placeRelative(0, topGap)
        scroller.placeRelative(0, bodyStart)
    }
}

/** Glass bottom-sheet chrome (scrim + panel + grab rail), MirrorSheet-consistent. */
@Composable
private fun InfoSheetPanel(
    title: String,
    onDismiss: () -> Unit,
    canDismiss: Boolean = true,
    content: @Composable ColumnScope.() -> Unit,
) {
    // Keep this on the existing room window; do not create an independent
    // preview window or release the gallery's secure-window lease.
    androidx.activity.compose.BackHandler { if (canDismiss) onDismiss() }
    BoxWithConstraints(Modifier.fillMaxSize().background(Color(0x66000000))
        .shellDestinationViewport(dockFootprint = null)) {
        Box(Modifier.matchParentSize().clickable(enabled = canDismiss, onClick = onDismiss).clearAndSetSemantics {})
        val shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp)
        val gutters = infoSheetGutters(constraints.maxWidth, LocalDensity.current)
        val header: @Composable () -> Unit = {
            Row(Modifier.fillMaxWidth().padding(start = gutters.title), verticalAlignment = Alignment.CenterVertically) {
                Text(title, color = BotanicalChrome.text, fontSize = 19.sp, lineHeight = 24.sp, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.weight(1f).semantics { heading() })
                Box(Modifier.size(48.dp).clip(RoundedCornerShape(14.dp))
                    .clickable(enabled = canDismiss, role = Role.Button, onClick = onDismiss), contentAlignment = Alignment.Center) {
                    MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(19.dp), description = "Close $title")
                }
            }
        }
        val bodyScroll = rememberScrollState()
        SubcomposeLayout(
            Modifier.align(Alignment.BottomCenter).widthIn(max = 560.dp).fillMaxWidth()
                .heightIn(max = maxHeight).clip(shape).background(BotanicalChrome.sheet)
                .then(if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.border(1.dp, BotanicalChrome.border, shape) else Modifier)
                .semantics { paneTitle = title }
                .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
                .padding(start = gutters.start, end = gutters.end),
        ) { bounds ->
            measureInfoSheet(bounds, header) { titleInScroll ->
                Column(Modifier.fillMaxWidth().verticalScroll(bodyScroll)) {
                    if (titleInScroll) {
                        Spacer(Modifier.height(5.dp))
                        header()
                    }
                    Column(Modifier.fillMaxWidth().padding(top = 4.dp, bottom = 14.dp), content = content)
                }
            }
        }
    }
}

/** Icon-tile sheet header (automation create/edit sheets). */
@Composable
private fun InfoSheetHeader(icon: String, subtitle: String) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Box(
            Modifier
                .size(36.dp)
                .clip(RoundedCornerShape(12.dp))
                .background(BotanicalChrome.selectionLow),
            contentAlignment = Alignment.Center,
        ) {
            MirrorLucideIcon(icon, tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(subtitle, color = BotanicalChrome.muted, fontSize = 13.sp, lineHeight = 18.sp)
        }
    }
}

/** Uppercase form label + live "n/max" counter. */
@Composable
private fun InfoFormLabel(label: String, counter: String) {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 4.dp)
            .padding(bottom = 4.dp),
        verticalAlignment = Alignment.Bottom,
    ) {
        Text(
            label.uppercase(),
            color = MirrorArt.Faint,
            fontSize = 10.sp,
            fontWeight = FontWeight.Bold,
            letterSpacing = 1.4.sp,
            modifier = Modifier.weight(1f),
        )
        Text(counter, color = MirrorArt.Faint, fontSize = 10.sp, fontWeight = FontWeight.Medium)
    }
}

/** Glass text field with honest rose border while invalid. */
@Composable
private fun InfoInputField(
    value: String,
    onValueChange: (String) -> Unit,
    placeholder: String,
    invalid: Boolean,
    singleLine: Boolean,
    label: String = placeholder,
    enabled: Boolean = true,
) {
    var focused by remember { mutableStateOf(false) }
    BasicTextField(
        value = value,
        onValueChange = onValueChange,
        singleLine = singleLine,
        enabled = enabled,
        textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp, fontWeight = FontWeight.Medium),
        cursorBrush = SolidColor(BotanicalChrome.accent),
        decorationBox = { inner ->
            Box(
                Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .background(BotanicalChrome.field)
                    .border(
                        1.dp,
                        if (invalid) InfoInk.RoseStrong else if (focused) BotanicalChrome.accent else BotanicalChrome.border,
                        RoundedCornerShape(16.dp),
                    )
                    .heightIn(min = if (singleLine) 48.dp else 72.dp)
                    .padding(horizontal = 12.dp, vertical = 10.dp),
                contentAlignment = if (singleLine) Alignment.CenterStart else Alignment.TopStart,
            ) {
                if (value.isEmpty()) {
                    Text(placeholder, color = BotanicalChrome.muted, fontSize = 14.sp, modifier = Modifier.clearAndSetSemantics {})
                }
                Box(Modifier.fillMaxWidth()) { inner() }
            }
        },
        modifier = Modifier.fillMaxWidth().onFocusChanged { focused = it.hasFocus }
            .semantics { contentDescription = label },
    )
}

/** Small glass retry pill for failed loads (sheet glass language). */
@Composable
private fun InfoRetryPill(onRetry: () -> Unit) {
    Row(
        Modifier
            .clip(CircleShape)
            .background(BotanicalChrome.field)
            .border(1.dp, BotanicalChrome.border, CircleShape)
            .heightIn(min = 48.dp)
            .clickable(role = Role.Button, onClick = onRetry)
            .padding(horizontal = 12.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        MirrorLucideIcon("LRefreshCw", tint = BotanicalChrome.accent, modifier = Modifier.size(12.dp))
        Text("Retry", color = BotanicalChrome.accent, fontSize = 11.sp, fontWeight = FontWeight.Bold)
    }
}

/** Member search pill (only surfaced past 8 members, web parity). */
@Composable
private fun InfoSearchField(query: String, placeholder: String, onQuery: (String) -> Unit, onClear: () -> Unit) {
    var focused by remember { mutableStateOf(false) }
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(BotanicalChrome.field)
            .border(1.dp, if (focused) BotanicalChrome.accent else BotanicalChrome.border, RoundedCornerShape(14.dp))
            .padding(start = 12.dp, end = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        MirrorLucideIcon("LSearch", tint = BotanicalChrome.accent, modifier = Modifier.size(14.dp))
        BasicTextField(
            value = query,
            onValueChange = { if (it.length <= 40) onQuery(it) },
            singleLine = true,
            textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp, lineHeight = 19.sp),
            cursorBrush = SolidColor(BotanicalChrome.accent),
            modifier = Modifier.weight(1f).onFocusChanged { focused = it.hasFocus }
                .semantics { contentDescription = placeholder.trimEnd('…', '.') },
            decorationBox = { inner ->
                Box(Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(vertical = 8.dp),
                    contentAlignment = Alignment.CenterStart) {
                    if (query.isEmpty()) Text(placeholder, color = BotanicalChrome.muted, fontSize = 14.sp,
                        modifier = Modifier.clearAndSetSemantics {}, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    inner()
                }
            },
        )
        if (query.isNotEmpty()) {
            Box(
                Modifier
                    .size(48.dp)
                    .clip(CircleShape)
                    .clickable(role = Role.Button, onClick = onClear),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LSearchX", tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp), description = "Clear search")
            }
        }
    }
}

// The page ====================================================================

/**
 * The full-screen room-info page (web #/room/<id>/info). Hosted by the room
 * surface; [onChanged] tells the host a gateway mutation landed, [onDismiss]
 * pops the page, [onOpenManager] opens the classic group manager.
 */
@Composable
internal fun MirrorRoomInfoPage(
    conversationId: String,
    viewerId: String,
    viewerName: String,
    repository: PulseRepository,
    presence: Set<String>,
    onChanged: () -> Unit,
    onDismiss: () -> Unit,
    onLeft: () -> Unit,
    onOpenManager: () -> Unit,
    onOpenBookmarks: () -> Unit,
    onPhotoPolicy: (String) -> Unit,
    photoPolicyFailed: Boolean,
    // R72 - the web #/user/:id page (member row tap = openProfileForUser)
    onOpenUser: (String) -> Unit = {},
    onCompareTheme: ((MirrorThemeComparisonDraft) -> Unit)? = null,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    // server truth (fetched on open + after every mutation + 20s loop)
    var meta by remember { mutableStateOf<GroupMeta?>(null) }
    var metaFailed by remember { mutableStateOf(false) }
    var metaTicket by remember { mutableStateOf(0L) }
    val statsEpoch = repository.attachmentSessionKey()
    var pinnedCount by remember(repository, conversationId, viewerId, statsEpoch) { mutableStateOf<Int?>(null) }
    var pinReadFailed by remember(repository, conversationId, viewerId, statsEpoch) { mutableStateOf(false) }
    var pinReading by remember(repository, conversationId, viewerId, statsEpoch) { mutableStateOf(false) }
    var automations by remember { mutableStateOf<List<Automation>>(emptyList()) }
    var automationsLoading by remember { mutableStateOf(true) }
    var automationsLoaded by remember { mutableStateOf(false) }
    var automationSnapshotOwner by remember { mutableStateOf<String?>(null) }
    var automationsError by remember { mutableStateOf<String?>(null) }
    var automationsBusy by remember { mutableStateOf(false) }
    val automationGate = remember(repository, conversationId) { RoomControlGate { repository.attachmentSessionKey() } }
    androidx.compose.runtime.DisposableEffect(automationGate) { onDispose { automationGate.invalidate() } }
    var directory by remember { mutableStateOf<List<User>>(emptyList()) }
    var directoryFailed by remember { mutableStateOf(false) }
    var safetyRow by remember(repository, conversationId, viewerId, repository.attachmentSessionKey()) { mutableStateOf<SafetyState?>(null) }

    // live flows
    val conversations by repository.observeConversations("").collectAsState(initial = emptyList<Conversation>())
    val sharedHistory by key(repository, conversationId, viewerId, statsEpoch) {
        remember(repository, conversationId, viewerId, statsEpoch) {
            if (statsEpoch == null || repository.viewerId != viewerId) flowOf<InfoSharedHistory?>(null)
            else repository.observeMessages(conversationId).map<List<Message>, InfoSharedHistory?> { rows ->
                if (repository.viewerId != viewerId || repository.attachmentSessionKey() != statsEpoch) return@map null
                val readable = rows.filter { message ->
                    message.conversationId == conversationId && !message.isDeleted && !message.viewOnce &&
                        !message.hasUnrevealedMask && message.allowsDetachedInteractionBody &&
                        !message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX) &&
                        (message.expiresAtEpochMs?.let { it > System.currentTimeMillis() } ?: (message.expiresAtRaw == null))
                }
                InfoSharedHistory(
                    photos = readable.filter { message ->
                        message.kind == Message.Kind.IMAGE && !message.imagePath.isNullOrBlank() &&
                            app.pulse.core.media.AnuxeveGif.remotePath(message.imagePath) == null
                    }.sortedByDescending { it.createdAt },
                    visibleMessages = readable.size,
                    linkedMessages = readable.count { INFO_LINK_REGEX.containsMatchIn(it.body) },
                )
            }.catch { error -> if (error is CancellationException) throw error else emit(null) }
        }.collectAsStateWithLifecycle(initialValue = null)
    }
    var selectedPhotoId by remember(conversationId, viewerId, statsEpoch) { mutableStateOf<String?>(null) }
    val selectedPhoto = sharedHistory?.photos?.firstOrNull {
        it.id == selectedPhotoId && (it.expiresAtEpochMs?.let { deadline -> deadline > System.currentTimeMillis() } != false)
    }
    LaunchedEffect(selectedPhotoId, selectedPhoto) {
        if (selectedPhoto == null) selectedPhotoId = null
    }
    val convThemes by repository.convThemes.collectAsState(initial = emptyMap<String, ConvTheme>())
    val prefs by repository.pulsePrefs.collectAsState(initial = WirePulsePrefs())

    val personalPrivacy by androidx.compose.runtime.key(repository, conversationId, repository.attachmentSessionKey()) {
        remember { repository.observePersonalScreenPrivacy(conversationId) }.collectAsStateWithLifecycle(
            initialValue = app.pulse.domain.model.PersonalScreenPrivacy())
    }

    var moreContact by remember(repository, conversationId, statsEpoch) { mutableStateOf(false) }
    var showContactMute by remember(repository, conversationId, statsEpoch) { mutableStateOf(false) }
    var showPhotoPolicy by remember(repository, conversationId, statsEpoch) { mutableStateOf(false) }
    val photoPolicy = app.pulse.ui.media.LocalChatPhotoDownload.current
    // row/UI state
    var ttlOpen by remember { mutableStateOf(false) }
    var slowOpen by remember { mutableStateOf(false) }
    var themeOpen by remember(conversationId) { mutableStateOf(false) }
    var themeBusy by remember(conversationId) { mutableStateOf(false) }
    var themeBasis by remember(conversationId) { mutableStateOf<app.pulse.domain.model.ConvThemeReview?>(null) }
    var themeError by remember(conversationId) { mutableStateOf<String?>(null) }
    var themeReviewAttempt by remember(conversationId) { mutableStateOf(0) }
    suspend fun themeAction(block: suspend () -> Result<app.pulse.domain.model.ConvThemeReview>): Result<app.pulse.domain.model.ConvThemeReview> = try { block() }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (failure: Exception) { Result.failure(failure) }
    LaunchedEffect(themeOpen, conversationId, themeReviewAttempt) {
        if (!themeOpen) { themeBasis = null; return@LaunchedEffect }
        themeBasis = null; themeBusy = true; themeError = null
        val result = themeAction { repository.refreshConvTheme(conversationId) }
        themeBasis = result.getOrNull()
        themeError = result.exceptionOrNull()?.message
        themeBusy = false
    }
    var addOpen by remember { mutableStateOf(false) }
    var safetyOpen by remember { mutableStateOf(false) }
    var createOpen by remember { mutableStateOf(false) }
    var editTarget by remember { mutableStateOf<Automation?>(null) }
    var memberFilter by remember { mutableStateOf("") }
    var mutePending by remember { mutableStateOf(false) }
    var ttlPending by remember { mutableStateOf(false) }
    var slowPending by remember { mutableStateOf(false) }
    var broadcastReview by remember(conversationId, viewerId) { mutableStateOf<Boolean?>(null) }
    var broadcastPending by remember { mutableStateOf(false) }
    var invitePending by remember { mutableStateOf(false) }
    var reviewedInviteRevocation by remember(conversationId, viewerId) { mutableStateOf<String?>(null) }
    var photoBusy by remember { mutableStateOf(false) }
    val photoGate = remember(repository, conversationId) { RoomControlGate { repository.attachmentSessionKey() } }
    var photoTicket by remember(photoGate) { mutableStateOf<RoomControlGate.Ticket?>(null) }
    var photoScope by remember(photoGate) { mutableStateOf<PulseRepository?>(null) }
    var photoExpected by remember(photoGate) { mutableStateOf<String?>(null) }
    var photoJob by remember(photoGate) { mutableStateOf<kotlinx.coroutines.Job?>(null) }
    androidx.compose.runtime.DisposableEffect(photoGate) {
        onDispose { photoGate.invalidate(); photoJob?.cancel() }
    }
    val privacyGate = remember(repository, conversationId, viewerId, statsEpoch) {
        RoomControlGate { repository.attachmentSessionKey().takeIf { repository.viewerId == viewerId } }
    }
    androidx.compose.runtime.DisposableEffect(privacyGate) { onDispose { privacyGate.invalidate() } }
    var myPrivacyLocal by remember(privacyGate) { mutableStateOf<Boolean?>(null) }
    var everyonePrivacyLocal by remember(privacyGate) { mutableStateOf<Boolean?>(null) }
    var privacyUnconfirmed by remember(privacyGate) { mutableStateOf(false) }
    val privacyBusy = myPrivacyLocal != null || everyonePrivacyLocal != null
    var armedId by remember { mutableStateOf<String?>(null) }
    var armedKind by remember { mutableStateOf("") }
    var rolePendingId by remember { mutableStateOf<String?>(null) }
    var note by remember { mutableStateOf("") }
    var noteIsError by remember { mutableStateOf(false) }

    // inline note (replaces web toasts; clears itself after 2.6s)
    LaunchedEffect(note) {
        if (note.isNotEmpty()) {
            delay(2600)
            note = ""
        }
    }

    suspend fun <T> repositoryResult(block: suspend () -> Result<T>): Result<T> = try {
        withContext(Dispatchers.IO) { block() }
    } catch (cancelled: CancellationException) {
        throw cancelled
    } catch (error: Exception) {
        Result.failure(error)
    }

    suspend fun refreshMeta() {
        val target = repository.boundToCurrentAccount()
        val epoch = target.attachmentSessionKey() ?: return
        if (target.viewerId != viewerId) return
        val ticket = ++metaTicket
        val res = repositoryResult {
            if (target.viewerId != viewerId || target.attachmentSessionKey() != epoch) throw CancellationException("Account changed")
            target.groupMeta(conversationId)
        }
        currentCoroutineContext().ensureActive()
        if (ticket != metaTicket || target.viewerId != viewerId || target.attachmentSessionKey() != epoch ||
            repository.attachmentSessionKey() != epoch) return
        meta = res.getOrNull()
        metaFailed = res.isFailure
    }

    suspend fun refreshPinned() {
        if (statsEpoch == null || pinReading || repository.viewerId != viewerId ||
            repository.attachmentSessionKey() != statsEpoch) return
        pinReading = true
        pinReadFailed = false
        try {
            val owned = repository.boundToCurrentAccount()
            if (owned.viewerId != viewerId || owned.attachmentSessionKey() != statsEpoch) return
            val result = repositoryResult { Result.success(owned.pinnedMessages(conversationId)) }
            currentCoroutineContext().ensureActive()
            if (repository.viewerId != viewerId || repository.attachmentSessionKey() != statsEpoch) return
            pinnedCount = result.getOrNull()?.count { it.conversationId == conversationId && !it.isDeleted }
            pinReadFailed = result.isFailure
        } finally {
            pinReading = false
        }
    }

    suspend fun refreshAutomations() {
        val ticket = automationGate.beginRead() ?: return
        if (automationSnapshotOwner != ticket.owner) { automations = emptyList(); automationsLoaded = false }
        automationsLoading = true
        automationsError = null
        try {
            val res = repositoryResult { repository.automations(conversationId) }
            currentCoroutineContext().ensureActive()
            if (!automationGate.isCurrent(ticket)) return
            automations = res.getOrDefault(emptyList())
            automationsLoaded = res.isSuccess
            if (res.isSuccess) automationSnapshotOwner = ticket.owner
            automationsError = if (res.isFailure) res.exceptionOrNull()?.message ?: "Could not load automations. Try again." else null
        } finally { if (automationGate.isCurrent(ticket)) automationsLoading = false }
    }

    suspend fun <T> changeAutomation(operation: suspend () -> Result<T>, apply: (T) -> Unit): Result<T> {
        if (!automationsLoaded || automationSnapshotOwner != repository.attachmentSessionKey()) return Result.failure(IllegalStateException("Load the automation list before changing it."))
        val ticket = automationGate.beginWrite() ?: return Result.failure(IllegalStateException("Another change is still pending."))
        automationsBusy = true
        automationsLoading = false
        try {
            currentCoroutineContext().ensureActive()
            if (!automationGate.isCurrent(ticket)) throw CancellationException("Account changed")
            val value = repositoryResult(operation).getOrThrow()
            currentCoroutineContext().ensureActive()
            if (!automationGate.isCurrent(ticket)) throw CancellationException("Room manager changed")
            apply(value)
            return Result.success(value)
        } catch (cancelled: CancellationException) { throw cancelled
        } catch (error: Exception) { return Result.failure(error)
        } finally {
            if (automationGate.finishWrite(ticket)) {
                automationsBusy = false
                if (repository.attachmentSessionKey() != ticket.owner) {
                    automations = emptyList(); automationsLoaded = false
                    automationsError = "Account changed. Reopen this room."
                }
            }
        }
    }

    fun applyAutomation(row: Automation) {
        automations = if (automations.any { it.id == row.id }) automations.map { if (it.id == row.id) row else it } else automations + row
    }

    suspend fun refreshUsers() {
        val res = repositoryResult { repository.users() }
        directoryFailed = res.isFailure
        res.onSuccess { directory = it }
    }

    suspend fun refreshAll() {
        refreshMeta()
        refreshPinned()
        refreshAutomations()
        // The people directory backs group member pickers, not DM identity.
        // Don't enumerate unrelated people just to display a contact handle.
        if (meta?.isGroup == true || conversations.any { it.id == conversationId && it.kind != Conversation.Kind.DM }) refreshUsers()
    }

    suspend fun refreshSafetyRow(peer: String) {
        val owner = repository.attachmentSessionKey() ?: return
        val res = repositoryResult { repository.safetyState(peer) }
        if (repository.attachmentSessionKey() == owner) {
            safetyRow = res.getOrNull()?.takeIf { it.peerId == peer && app.pulse.protocol.SafetyGrid.groups(it.safetyNumber).isNotEmpty() }
        }
    }

    // on open + a 20s meta refresh loop while open (web refetchInterval 30s)
    LaunchedEffect(repository, conversationId, viewerId, statsEpoch) {
        if (statsEpoch == null || repository.viewerId != viewerId) return@LaunchedEffect
        refreshAll()
        while (true) {
            delay(20_000)
            refreshMeta()
        }
    }

    fun showNote(text: String, isError: Boolean) {
        note = text
        noteIsError = isError
    }

    fun arm(kind: String, id: String) {
        armedId = id
        armedKind = kind
        scope.launch {
            delay(2600)
            if (armedId == id && armedKind == kind) {
                armedId = null
                armedKind = ""
            }
        }
    }

    fun tapConfirm(kind: String, id: String, run: () -> Unit) {
        if (armedId == id && armedKind == kind) {
            armedId = null
            armedKind = ""
            run()
        } else {
            arm(kind, id)
        }
    }

    // ---- mutations (repository calls on IO, state flips on Main) ----

    fun doMute(until: String?) {
        if (mutePending) return
        metaTicket++
        mutePending = true
        scope.launch {
            val res = repositoryResult { repository.setMutedUntil(conversationId, until) }
            metaTicket++
            mutePending = false
            res.onSuccess {
                showNote(if (until == null) "Notifications unmuted" else "Notifications muted", false)
            }.onFailure {
                showNote(it.message ?: "Could not update the mute", true)
            }
            refreshMeta()
            onChanged()
        }
    }

    fun commitTtl(ttlSeconds: Int) {
        val reviewed = meta ?: return
        val timer = reviewed.roomTimerReview ?: return
        val signed = repository.pushRegistrationScope() ?: return
        if (ttlPending || ttlSeconds == reviewed.ttlSeconds || signed.owner != viewerId) return
        metaTicket++
        ttlPending = true
        scope.launch {
            val res = try {
                repositoryResult { repository.setDisappearingTtl(conversationId, ttlSeconds, timer) }
            } finally { ttlPending = false }
            currentCoroutineContext().ensureActive()
            if (repository.pushRegistrationScope() != signed) return@launch
            metaTicket++
            res.onSuccess { applied ->
                meta = meta?.copy(ttlSeconds = applied.seconds, ttlRevision = applied.revision, roomTimerReview = applied)
                showNote(
                    if (applied.seconds == 0) "Disappearing messages off" else "New messages vanish after ${infoTtlLong(applied.seconds)}",
                    false,
                )
            }.onFailure {
                meta = null
                showNote(it.message ?: "Could not update disappearing messages", true)
            }
            refreshMeta()
            onChanged()
        }
    }

    fun changeScreenPrivacy(on: Boolean, personal: Boolean, retry: Boolean = false, reviewed: Boolean? = null) {
        if (!personal && reviewed == null) return
        val target = repository.boundToCurrentAccount()
        val ticket = privacyGate.beginWrite() ?: return
        if (target.viewerId != viewerId || target.attachmentSessionKey() != ticket.owner) {
            privacyGate.finishWrite(ticket)
            return
        }
        metaTicket++
        if (personal) myPrivacyLocal = on else everyonePrivacyLocal = on
        scope.launch {
            try {
                val res = repositoryResult {
                    if (target.viewerId != viewerId || target.attachmentSessionKey() != ticket.owner) throw CancellationException("Account changed")
                    if (personal && retry) target.retryPersonalScreenPrivacy(conversationId)
                    else if (personal) target.setMyScreenPrivacy(conversationId, on)
                    else target.setScreenPrivacy(conversationId, on, checkNotNull(reviewed))
                }
                currentCoroutineContext().ensureActive()
                if (!privacyGate.isCurrent(ticket)) return@launch
                metaTicket++
                res.onSuccess {
                    privacyUnconfirmed = false
                    showNote(if (personal) "Screen security updated for you" else "Room screen security updated", false)
                }.onFailure {
                    privacyUnconfirmed = true
                    showNote(it.message ?: "Could not confirm screen security", true)
                }
                refreshMeta()
                if (privacyGate.isCurrent(ticket)) onChanged()
            } finally {
                if (privacyGate.finishWrite(ticket)) {
                    if (personal) myPrivacyLocal = null else everyonePrivacyLocal = null
                }
            }
        }
    }

    fun setMyScreenPrivacy(on: Boolean) = changeScreenPrivacy(on, personal = true)
    fun setEveryoneScreenPrivacy(on: Boolean, reviewed: Boolean) = changeScreenPrivacy(on, personal = false, reviewed = reviewed)

    fun commitSlowMode(seconds: Int, reviewed: Int) {
        val epoch = repository.attachmentSessionKey() ?: return
        if (slowPending) return
        metaTicket++
        slowPending = true
        scope.launch {
            val res = try {
                if (repository.attachmentSessionKey() != epoch) return@launch
                repositoryResult { repository.setSlowMode(conversationId, seconds, reviewed) }
            } finally {
                metaTicket++
                slowPending = false
            }
            if (repository.attachmentSessionKey() != epoch) return@launch
            res.onSuccess {
                showNote(if (seconds > 0) "Slow mode on - members wait ${infoSlowLabel(seconds)}" else "Slow mode off", false)
            }.onFailure {
                showNote(it.message ?: "Could not update slow mode", true)
            }
            refreshMeta()
            onChanged()
        }
    }

    fun recoverTheme() {
        val reviewed = themeBasis ?: return
        if (themeBusy) return
        themeBusy = true; themeError = null
        scope.launch {
            val result = themeAction { repository.retryReviewedConvTheme(reviewed) }
            themeBasis = result.getOrNull() ?: themeAction { repository.refreshConvTheme(conversationId) }.getOrNull() ?: reviewed
            themeError = result.exceptionOrNull()?.message
            themeBusy = false
        }
    }
    fun commitTheme(theme: ConvTheme?, reviewed: ConvThemeReview, maySubmit: () -> Boolean,
        settled: (Boolean) -> Unit): Boolean {
        fun ownsEditor() = themeOpen && statsEpoch != null &&
            repository.viewerId == viewerId && repository.attachmentSessionKey() == statsEpoch
        if (!ownsEditor() || !maySubmit() || themeBusy || themeBasis != reviewed ||
            reviewed.unconfirmed || theme == reviewed.value) return false
        themeBusy = true; themeError = null
        scope.launch {
            var confirmed = false
            try {
                if (!ownsEditor() || !maySubmit() || themeBasis != reviewed) return@launch
                val result = themeAction { repository.setReviewedConvTheme(conversationId, theme, reviewed) }
                currentCoroutineContext().ensureActive()
                if (!ownsEditor()) return@launch
                val latest = result.getOrNull() ?: themeAction { repository.refreshConvTheme(conversationId) }.getOrNull()
                currentCoroutineContext().ensureActive()
                if (!ownsEditor()) return@launch
                themeBasis = latest ?: reviewed.copy(unconfirmed = true)
                themeError = result.exceptionOrNull()?.message
                // Equal current wallpaper after a failed write is not an acknowledgement.
                confirmed = result.getOrNull()?.let { !it.unconfirmed && it.value == theme } == true
            } finally {
                themeBusy = false
                if (ownsEditor()) settled(confirmed)
            }
        }
        return true
    }

    fun copyInvite(code: String) {
        val origin = PulseEndpoints.gatewayHttpUrl.trim().trimEnd('/')
        val base = if (origin.endsWith("/api")) origin.removeSuffix("/api") else origin
        val link = if (base.isNotBlank()) "$base/?join=$code" else code
        // R46 section-5 re-audit: the invite link is a room-access
        // credential copied out of the app - it rides the sensitive clip
        // flag like every other copy surface.
        app.pulse.ui.text.SensitiveClipboard.copy(context, "invite-link", link)
        showNote("Invite link copied", false)
    }

    fun changeInvite(reviewed: String? = null, revoke: Boolean = false) {
        if (invitePending) return
        val signed = repository.boundGroupInvites() ?: return
        val origin = signed.attachmentSessionKey() ?: return
        fun owns() = signed.viewerId == viewerId && signed.attachmentSessionKey() == origin && repository.attachmentSessionKey() == origin
        if (!owns()) return
        metaTicket++
        invitePending = true
        scope.launch {
            try {
                val note = if (revoke) {
                    signed.revokeReviewedGroupInvite(conversationId, requireNotNull(reviewed)).getOrThrow()
                    if (owns()) meta = meta?.copy(inviteCode = null)
                    "Invite link disabled."
                } else {
                    val code = signed.createReviewedGroupInvite(conversationId, reviewed != null, reviewed).getOrThrow()
                    if (owns()) { meta = meta?.copy(inviteCode = code); copyInvite(code) }
                    if (reviewed != null) "New link copied. The old link no longer works." else "Invite link ready."
                }
                if (owns()) showNote(note, false)
            } catch (cancelled: CancellationException) { throw cancelled } catch (failure: Exception) {
                if (owns()) {
                    meta = meta?.copy(inviteCode = null)
                    showNote(failure.message ?: "The link change couldn't be confirmed.", true)
                }
            } finally {
                invitePending = false
                if (owns()) { metaTicket++; refreshMeta(); onChanged() }
            }
        }
    }
    reviewedInviteRevocation?.let { reviewed ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { reviewedInviteRevocation = null },
            title = { Text("Disable this group link?") },
            text = { Text("Anyone with this link will no longer be able to use it. Current members stay in the group.") },
            confirmButton = { androidx.compose.material3.TextButton(onClick = {
                reviewedInviteRevocation = null
                changeInvite(reviewed, revoke = true)
            }) { Text("Disable link") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { reviewedInviteRevocation = null }) { Text("Cancel") } },
        )
    }

    fun changeReviewedAnnouncement(previous: Boolean) {
        if (broadcastPending || meta?.isAdmin != true) return
        val signed = repository.boundReviewedGroupMembers() ?: return
        val original = signed.attachmentSessionKey() ?: return
        fun owns() = signed.viewerId == viewerId && signed.attachmentSessionKey() == original && repository.attachmentSessionKey() == original
        if (!owns()) return
        broadcastPending = true
        scope.launch {
            try {
                signed.reviewedGroupAnnouncement(conversationId, previous, !previous).getOrThrow()
                if (owns()) showNote(if (previous) "Announcement mode off." else "Announcement mode on. Only admins can post.", false)
            } catch (cancelled: CancellationException) { throw cancelled } catch (failure: Exception) {
                if (owns()) showNote(failure.message ?: "Announcement mode wasn't confirmed.", true)
            } finally {
                broadcastPending = false
                if (owns()) { refreshMeta(); onChanged() }
            }
        }
    }
    broadcastReview?.let { previous ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { broadcastReview = null },
            title = { Text(if (previous) "Turn off announcement mode?" else "Turn on announcement mode?") },
            text = { Text(if (previous) "All current members can post again." else "Only group admins will be able to post.") },
            confirmButton = { androidx.compose.material3.TextButton(onClick = {
                broadcastReview = null; changeReviewedAnnouncement(previous)
            }) { Text(if (previous) "Turn off" else "Turn on") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { broadcastReview = null }) { Text("Cancel") } },
        )
    }

    fun changeReviewedMember(userId: String, previous: String?, next: String?) {
        if (rolePendingId != null || meta?.isAdmin != true) return
        val native = conversationId.startsWith("g_")
        val signed = (if (native) repository.boundReviewedGroupMembers() else repository.boundToCurrentAccount()) ?: return
        val original = signed.attachmentSessionKey() ?: return
        fun owns() = signed.viewerId == viewerId && signed.attachmentSessionKey() == original && repository.attachmentSessionKey() == original
        if (!owns()) return
        metaTicket++
        rolePendingId = userId
        scope.launch {
            try {
                if (native) signed.reviewedGroupMemberChange(conversationId, userId,
                    requireNotNull(previous) { "Review this member's current role." }, next).getOrThrow()
                else if (next == null) signed.kickMember(conversationId, userId).getOrThrow()
                else signed.setMemberRole(conversationId, userId, next == "admin").getOrThrow()
                if (owns()) showNote(when (next) {
                    "admin" -> "Promoted to admin"; "member" -> "Role set to member"; else -> "Removed from the group"
                }, false)
            } catch (cancelled: CancellationException) { throw cancelled } catch (failure: Exception) {
                if (owns()) showNote(failure.message ?: "The member change wasn't confirmed. Review the current roster.", true)
            } finally {
                rolePendingId = null
                if (owns()) { metaTicket++; refreshMeta(); onChanged() }
            }
        }
    }

    var leavingChannel by remember { mutableStateOf(false) }

    fun leaveChannel() {
        if (leavingChannel) return
        metaTicket++
        leavingChannel = true
        scope.launch {
            val res = repositoryResult { repository.unsubscribeChannel(conversationId) }
            metaTicket++
            leavingChannel = false
            res.onSuccess {
                withContext(Dispatchers.Main) {
                    onChanged()
                    onLeft()
                }
            }.onFailure {
                showNote(it.message ?: "Could not leave the channel", true)
            }
        }
    }

    // Reserve the original session before opening the external picker, not
    // when its result eventually returns. Interrupted ownership is never guessed.
    val pickImage = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        val ticket = photoTicket
        val signed = photoScope
        val expected = photoExpected
        photoTicket = null; photoScope = null; photoExpected = null
        if (ticket != null && photoGate.isCurrent(ticket)) {
            if (uri == null) {
                photoGate.finishWrite(ticket); photoBusy = false
            } else {
                photoJob = scope.launch {
                    try {
                        require(uri.scheme == "content") { "Choose a photo from the system picker" }
                        val dataUrl = app.pulse.ui.media.ImagePreparation.imageToDataUrl(context, uri).getOrThrow()
                        currentCoroutineContext().ensureActive()
                        if (!photoGate.isCurrent(ticket)) return@launch
                        if (conversationId.startsWith("g_")) {
                            checkNotNull(signed) { "Reopen group info to review the current photo." }
                                .saveReviewedGroupPhoto(conversationId, expected, dataUrl).getOrThrow()
                        } else {
                            val path = repository.uploadMedia(dataUrl).getOrThrow()
                            if (!photoGate.isCurrent(ticket)) return@launch
                            repository.setGroupPhoto(conversationId, path).getOrThrow()
                        }
                        currentCoroutineContext().ensureActive()
                        if (!photoGate.isCurrent(ticket)) return@launch
                        showNote("Photo updated", false)
                        refreshMeta()
                        if (photoGate.isCurrent(ticket)) onChanged()
                    } catch (cancelled: CancellationException) { throw cancelled } catch (error: Exception) {
                        if (photoGate.isCurrent(ticket)) {
                            showNote(error.message ?: "Could not confirm the photo update. Review the current photo.", true)
                            refreshMeta()
                        }
                    } finally {
                        if (photoGate.isCurrent(ticket)) {
                            photoGate.finishWrite(ticket); photoBusy = false; metaTicket++
                        }
                    }
                }
            }
        } else if (ticket != null || uri != null) {
            photoBusy = false
            if (uri != null) showNote("Photo selection was interrupted. Choose it again in this account.", true)
        }
    }

    // ---- derived state ----

    val conversation = conversations.firstOrNull { it.id == conversationId }
    val isGroup = conversation?.let { it.kind != Conversation.Kind.DM } ?: (meta?.isGroup ?: false)
    val members = remember(conversation) {
        (conversation?.members ?: emptyList()).sortedWith(
            compareBy({ if (it.role == "admin") 0 else 1 }, { it.name.lowercase(Locale.getDefault()) }),
        )
    }
    val adminCount = members.count { it.role == "admin" }
    val onlineCount = members.count { presence.contains(it.id) }
    val isChannel = (meta?.broadcastMode) ?: conversation?.isChannel ?: false
    val other = if (!isGroup) members.firstOrNull { it.id != viewerId } else null
    val peerId = if (!isGroup) (other?.id ?: conversation?.otherUserId) else null
    val title = if (isGroup) {
        conversation?.title?.takeIf { it.isNotBlank() } ?: "Group"
    } else {
        other?.name?.takeIf { it.isNotBlank() } ?: conversation?.title?.takeIf { it.isNotBlank() } ?: "Chat"
    }
    val mutedUntilIso = meta?.myMutedUntilIso
    val isMuted = mutedUntilIso != null && (MirrorRoomInstant(mutedUntilIso)?.isAfter(Instant.now()) == true)
    val themeOverride = convThemes[conversationId]
    val globalWallpaper = prefs.wallpaper
    val themeSummary = if (themeOverride == null) {
        "Global default · ${infoWallpaperLabel(globalWallpaper)}"
    } else {
        var text = "Custom · ${infoWallpaperLabel(themeOverride.wallpaper)}"
        val tintToken = themeOverride.tint
        if (tintToken != null) text += " · ${infoTintLabel(tintToken)} tint"
        text
    }
    val directoryById = remember(directory) { directory.associateBy { it.id } }
    var contactIdentity by remember(repository, conversationId, viewerId, statsEpoch, peerId) {
        mutableStateOf<app.pulse.domain.model.UserProfile?>(null)
    }
    LaunchedEffect(repository, conversationId, viewerId, statsEpoch, peerId, meta?.dmBlocked) {
        contactIdentity = null
        val peer = peerId ?: return@LaunchedEffect
        if (peer == viewerId || statsEpoch == null || meta?.dmBlocked != false) return@LaunchedEffect
        val target = repository.boundToCurrentAccount()
        if (target.viewerId != viewerId || target.attachmentSessionKey() != statsEpoch) return@LaunchedEffect
        val profile = repositoryResult { target.userProfile(peer) }.getOrNull()
        currentCoroutineContext().ensureActive()
        if (target.viewerId == viewerId && target.attachmentSessionKey() == statsEpoch &&
            repository.attachmentSessionKey() == statsEpoch && profile?.id == peer) contactIdentity = profile
    }
    val peerHandle = contactIdentity?.handle?.trim()?.removePrefix("@")?.takeIf { it.isNotBlank() }
    // An empty loaded projection is 0; an unresolved/blocked/retired account
    // is unavailable, including the message total. Never imply lifetime counts.
    val canShowDmStats = peerId != null && peerId != viewerId && conversation?.kind == Conversation.Kind.DM &&
        meta?.dmBlocked == false && statsEpoch != null && repository.viewerId == viewerId &&
        repository.attachmentSessionKey() == statsEpoch
    val sharedRooms = remember(peerId, conversations, canShowDmStats) {
        if (!canShowDmStats || peerId == null) null else conversations.filter { row ->
            row.memberIds.contains(peerId) || row.members.any { it.id == peerId }
        }
    }
    val memberQuery = memberFilter.trim().lowercase(Locale.getDefault())
    val visibleMembers = if (members.size <= 8 || memberQuery.isEmpty()) {
        members
    } else {
        members.filter {
            it.name.lowercase(Locale.getDefault()).contains(memberQuery) ||
                (directoryById[it.id]?.handle ?: "").lowercase(Locale.getDefault()).contains(memberQuery)
        }
    }
    val leaveArmed = armedId == viewerId && armedKind == "leave"
    // DM safety row rides the peer identity (refresh on open + peer change)
    LaunchedEffect(repository, conversationId, viewerId, repository.attachmentSessionKey(), peerId) {
        safetyRow = null
        if (peerId != null) refreshSafetyRow(peerId)
    }

    // ---- render ----

    val appearance = app.pulse.ui.LocalPulseUiTheme.current
    val useContactMaterial = !isGroup && referenceMaterialActive()
    val infoConfig = androidx.compose.ui.platform.LocalConfiguration.current
    val roomyContact = useContactMaterial && conversation?.kind == Conversation.Kind.DM && themeOverride == null &&
        (globalWallpaper ?: "none") == "none" && infoConfig.screenWidthDp in 360..600 &&
        infoConfig.screenHeightDp >= 620 && infoConfig.screenHeightDp > infoConfig.screenWidthDp &&
        androidx.compose.ui.platform.LocalDensity.current.fontScale <= 1.15f
    val detailsGround = if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.background(MirrorArt.Bg)
        else if (useContactMaterial) Modifier.referenceScene(ReferenceScene.Contact)
        else botanicalSurface(appearance, Modifier.background(MirrorArt.Bg))
    val galleryProtected = mirrorGalleryProtectionRequired(
        confirmedEveryone = meta?.screenPrivacy,
        // GroupMeta's legacy personal default is not a per-device confirmation.
        confirmedPersonal = personalPrivacy.on,
        writeBusy = privacyBusy,
        unconfirmed = privacyUnconfirmed || personalPrivacy.pending || personalPrivacy.unreadable ||
            statsEpoch == null || repository.viewerId != viewerId,
    )
    app.pulse.ui.security.SecureWindowProtection(galleryProtected && sharedHistory?.photos?.isNotEmpty() == true)
    selectedPhoto?.let { photo ->
        app.pulse.feature.chat.ImageLightbox(message = photo, secure = galleryProtected, onDismiss = { selectedPhotoId = null })
    }
    Box(Modifier.fillMaxSize()) {
        InfoRoomViewport(
            modifier = Modifier.fillMaxSize()
                .then(detailsGround)
                .then(if (addOpen || safetyOpen || createOpen || editTarget != null) Modifier.clearAndSetSemantics {} else Modifier)
                .shellDestinationViewport(dockFootprint = null),
            chrome = {
                InfoRoomHeaderFrame(hasOptions = !isGroup && peerId != null && peerId != viewerId) { scrollHeader ->
                    val backInteraction = remember { MutableInteractionSource() }
                    val backPressed by backInteraction.collectIsPressedAsState()
                    val backFocused by backInteraction.collectIsFocusedAsState()
                    Box(
                        Modifier
                            .size(48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(if (backPressed || backFocused) BotanicalChrome.pressedSurface else Color.Transparent)
                            .then(if (backFocused) Modifier.border(1.dp, BotanicalChrome.accent, RoundedCornerShape(14.dp)) else Modifier)
                            .clickable(interactionSource = backInteraction, indication = null, role = Role.Button, onClick = onDismiss),
                        contentAlignment = Alignment.Center,
                    ) {
                        MirrorLucideIcon("LChevronLeft", tint = MirrorArt.TextSoft, modifier = Modifier.size(19.dp), description = "Back to conversation")
                    }
                    if (isGroup) {
                        Text("Group info", color = BotanicalChrome.text, fontSize = 16.sp, fontWeight = FontWeight.SemiBold,
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f).padding(start = 6.dp).semantics { heading() })
                    } else if (peerId != null && peerId != viewerId) {
                        if (!scrollHeader) Spacer(Modifier.weight(1f))
                        Box {
                            Box(Modifier.size(48.dp).clip(RoundedCornerShape(14.dp))
                                .clickable(role = Role.Button) { moreContact = true },
                                contentAlignment = Alignment.Center) {
                                MirrorLucideIcon("LKebab", tint = BotanicalChrome.text, modifier = Modifier.size(18.dp), description = "Contact options")
                            }
                            androidx.compose.material3.DropdownMenu(expanded = moreContact, onDismissRequest = { moreContact = false }) {
                                androidx.compose.material3.DropdownMenuItem(text = { Text("Contact profile & safety") }, onClick = {
                                    moreContact = false; onOpenUser(peerId)
                                })
                                androidx.compose.material3.DropdownMenuItem(text = { Text("Bookmarked messages") }, onClick = {
                                    moreContact = false; onOpenBookmarks()
                                })
                            }
                        }
                    }
                }
            },
            notice = if (note.isNotEmpty()) ({ InfoRoomNotice(note, noteIsError) }) else null,
        ) { noticeInScroll ->
            var photosViewportPx by remember { mutableStateOf(-1) }
            Column(
                Modifier
                    .fillMaxSize()
                    .onSizeChanged { photosViewportPx = it.height }
                    .verticalScroll(rememberScrollState())
                    .padding(start = 12.dp, end = 12.dp, top = 4.dp, bottom = 32.dp),
            ) {
                if (noticeInScroll) InfoRoomNotice(note, noteIsError, horizontalPadding = 2.dp)
                Column(
                    Modifier.fillMaxWidth().padding(horizontal = 12.dp).padding(
                        top = if (isGroup || roomyContact) 8.dp else 14.dp, bottom = if (roomyContact) 2.dp else 6.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(7.dp),
                ) {
                    if (isGroup) {
                        Box {
                            MirrorAvatar(title, null, true, conversationId, false, false, 64, 32, photo = meta?.photo)
                            if (meta?.isAdmin == true) {
                                val camInteraction = remember { MutableInteractionSource() }
                                val camPressed by camInteraction.collectIsPressedAsState()
                                Box(
                                    Modifier
                                        .align(Alignment.BottomEnd)
                                        .offset(x = 4.dp, y = 4.dp)
                                        .size(32.dp)
                                        .clip(CircleShape)
                                        .background(if (camPressed) MirrorArt.ChipActive else Color(0xF21C1610))
                                        .border(1.dp, MirrorArt.Hairline, CircleShape)
                                        .clickable(
                                            interactionSource = camInteraction,
                                            indication = null,
                                            enabled = !photoBusy,
                                        ) {
                                            photoGate.beginWrite()?.let { ticket ->
                                                val signed = repository.boundGroupPhoto()
                                                if (conversationId.startsWith("g_") && signed == null) {
                                                    photoGate.finishWrite(ticket)
                                                    showNote("Reopen group info to review the current photo.", true)
                                                    return@let
                                                }
                                                photoScope = signed; photoExpected = meta?.photo
                                                photoTicket = ticket; photoBusy = true; metaTicket++
                                                try {
                                                    pickImage.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                                                } catch (_: Exception) {
                                                    photoTicket = null; photoScope = null; photoExpected = null
                                                    photoBusy = false; photoGate.finishWrite(ticket)
                                                    showNote("Photo picker is unavailable", true)
                                                }
                                            }
                                        },
                                    contentAlignment = Alignment.Center,
                                ) {
                                    if (photoBusy) {
                                        InfoSpinner(MirrorArt.Accent2, Modifier.size(14.dp))
                                    } else {
                                        MirrorLucideIcon("LCamera", tint = MirrorArt.Accent2, modifier = Modifier.size(14.dp))
                                    }
                                }
                            }
                        }
                    } else {
                        MirrorAvatar(
                            name = other?.name ?: title,
                            color = contactIdentity?.color ?: other?.color,
                            isGroup = false,
                            groupId = "",
                            online = other != null && presence.contains(other.id),
                            showPresence = other != null && presence.contains(other.id),
                            sizeDp = 86,
                            cornerDp = 43,
                            photo = if (contactIdentity != null) contactIdentity?.avatar else other?.avatar ?: conversation?.avatar,
                            avatarSubject = peerId,
                        )
                    }
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        if (meta == null && conversation == null) {
                            InfoPendingNotice(
                                if (metaFailed || statsEpoch == null) "Conversation details unavailable" else "Loading conversation details…",
                                unavailable = metaFailed || statsEpoch == null,
                            )
                        } else {
                            Text(
                                title,
                                color = BotanicalChrome.text,
                                fontSize = if (isGroup) 23.sp else 26.sp,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 3,
                                overflow = TextOverflow.Ellipsis,
                                textAlign = TextAlign.Center,
                                modifier = Modifier.semantics { heading() },
                            )
                            if (isGroup) {
                                val memberWord = when {
                                    members.size == 1 && isChannel -> "subscriber"
                                    members.size == 1 -> "member"
                                    isChannel -> "subscribers"
                                    else -> "members"
                                }
                                Text(
                                    "${members.size} $memberWord · $onlineCount online",
                                    color = MirrorArt.Faint,
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Medium,
                                )
                            } else {
                                Text(
                                    peerHandle?.let { "@$it" } ?: "Direct chat",
                                    color = BotanicalChrome.muted,
                                    fontSize = 14.sp,
                                    fontWeight = FontWeight.Medium,
                                    textAlign = TextAlign.Center,
                                )
                            }
                            val description = meta?.description
                            if (!description.isNullOrBlank()) {
                                Text(
                                    description,
                                    color = MirrorArt.Faint,
                                    fontSize = 12.sp,
                                    lineHeight = 17.sp,
                                    maxLines = 2,
                                    overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.padding(top = 4.dp),
                                    textAlign = TextAlign.Center,
                                )
                            }
                            Row(
                                Modifier.padding(top = 8.dp),
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                if (isChannel) {
                                    Row(
                                        Modifier
                                            .clip(CircleShape)
                                            .background(InfoInk.AmberSoft)
                                            .padding(horizontal = 8.dp, vertical = 3.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                                    ) {
                                        MirrorLucideIcon("LMegaphone", tint = MirrorArt.Accent2, modifier = Modifier.size(12.dp))
                                        Text(
                                            "Announcements only",
                                            color = MirrorArt.Accent2,
                                            fontSize = 10.sp,
                                            fontWeight = FontWeight.Bold,
                                        )
                                    }
                                }
                                val ttlBadge = meta?.ttlSeconds ?: 0
                                if (ttlBadge > 0) {
                                    Row(
                                        Modifier
                                            .clip(CircleShape)
                                            .background(InfoInk.AmberSoft)
                                            .padding(horizontal = 8.dp, vertical = 3.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                                    ) {
                                        MirrorLucideIcon("LTimer", tint = MirrorArt.Accent2, modifier = Modifier.size(12.dp))
                                        Text(
                                            "Disappearing · ${infoTtlLabel(ttlBadge)}",
                                            color = MirrorArt.Accent2,
                                            fontSize = 10.sp,
                                            fontWeight = FontWeight.Bold,
                                        )
                                    }
                                }
                            }
                        }
                    }
                }

                Spacer(Modifier.height(if (roomyContact) 6.dp else 10.dp))

                // These are counts from locally readable history, not the full conversation.
                val stats = if (isGroup) listOf(
                    "Loaded photos" to sharedHistory?.photos?.size,
                    "Loaded links" to sharedHistory?.linkedMessages,
                    "Pinned" to pinnedCount,
                ) else listOf(
                    "Messages" to sharedHistory?.visibleMessages?.takeIf { canShowDmStats },
                    "Groups" to sharedRooms?.count { it.kind == Conversation.Kind.GROUP && !it.isChannel },
                    "Spaces" to sharedRooms?.count { it.kind == Conversation.Kind.SPACE },
                )
                BoxWithConstraints(Modifier.fillMaxWidth()) {
                    val scale = androidx.compose.ui.platform.LocalDensity.current.fontScale
                    val stackStats = maxWidth < (270 * scale).dp
                    InfoGlassCard(Modifier.fillMaxWidth()) {
                        if (stackStats) {
                            Column(Modifier.padding(vertical = 4.dp)) {
                                stats.forEach { (label, value) -> InfoStatTile(label, value, Modifier.fillMaxWidth(), horizontal = true) }
                            }
                        } else {
                            Row(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                                stats.forEach { (label, value) -> InfoStatTile(label, value, Modifier.weight(1f)) }
                            }
                        }
                    }
                }
                if (!isGroup) Text("Loaded messages · shared rooms in your chat list",
                    color = BotanicalChrome.muted, fontSize = 11.sp, lineHeight = 15.sp,
                    modifier = Modifier.padding(horizontal = 5.dp, vertical = 5.dp))
                if (pinReadFailed && isGroup) {
                    app.pulse.ui.PulseRecoveryNotice(message = "The pinned count is unavailable.",
                        actionLabel = "Retry pinned count", onAction = { scope.launch { refreshPinned() } }, pinnedDark = true)
                }

                Spacer(Modifier.height(if (roomyContact) 5.dp else 10.dp))
                InfoSharedPhotos(sharedHistory?.photos, contact = !isGroup, roomyContact = roomyContact,
                    viewportHeightPx = photosViewportPx, onOpen = { selectedPhotoId = it.id })
                Spacer(Modifier.height(10.dp))

                // Personal quick actions remain available even when the server-only
                // group controls cannot be fetched. Do not present a counterfeit chat lock.
                if (!isGroup) {
                    Text("Chat settings", color = BotanicalChrome.muted, fontSize = 13.sp, fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.padding(start = 3.dp, top = 3.dp, bottom = 9.dp).semantics { heading() })
                    InfoGlassCard(Modifier.fillMaxWidth(), cornerRadius = ReferenceMeasure.contactRadius) {
                        InfoReferenceAction("LBell", "Notifications", if (isMuted) "Muted" else "Conversation alerts") {
                            showContactMute = !showContactMute
                        }
                        if (showContactMute) {
                            if (meta == null) Text("Connect to change notification settings.", color = BotanicalChrome.muted,
                                fontSize = 12.sp, modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp))
                            else Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 12.dp),
                                horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                                if (isMuted) InfoGlassChip("Unmute", amber = true, enabled = !mutePending) { doMute(null) }
                                else for (preset in listOf("8h","1w","always")) InfoGlassChip(if (preset=="always") "Always" else preset,
                                    enabled = !mutePending) { doMute(preset) }
                            }
                        }
                        InfoReferenceAction("LImage", "Media visibility", "Photo preview preference for all chats on this device") {
                            showPhotoPolicy = !showPhotoPolicy
                        }
                        if (showPhotoPolicy) {
                            Text("Applies to chat photos on this device, not just this conversation.",
                                color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp,
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp))
                            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).selectableGroup().padding(horizontal = 8.dp),
                                horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                                listOf("any" to "Any network", "unmetered" to "Unmetered", "manual" to "Manual").forEach { (value, label) ->
                                    InfoGlassChip(label, amber = photoPolicy == value, selectedOption = photoPolicy == value) { onPhotoPolicy(value) }
                                }
                            }
                            if (photoPolicyFailed) Text("Couldn’t save the photo setting.", color = InfoInk.Rose, fontSize = 12.sp)
                        }
                        InfoReferenceAction("LBookmark", "Bookmarked", "Saved messages from this chat", onOpenBookmarks)
                        // This is the room's actual OS capture/recents protection.
                        // It is not a PIN or a per-chat biometric lock.
                        meta?.let {
                            val shielded = myPrivacyLocal ?: personalPrivacy.on ?: true
                            InfoToggleRow(
                                icon = "LShieldCheck", title = "Screen privacy",
                                description = if (privacyBusy || privacyUnconfirmed || personalPrivacy.pending || personalPrivacy.on == null)
                                    "Protection stays on until the setting is confirmed" else "Blocks screenshots and hides previews in recent apps on this device",
                                checked = shielded, enabled = !privacyBusy, onCheckedChange = ::setMyScreenPrivacy,
                            )
                        }
                    }
                    Spacer(Modifier.height(10.dp))
                }
                // Advanced controls reflect the server response, never fixture guesses.
                when {
                    metaFailed -> InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                        Column(
                            Modifier
                                .fillMaxWidth()
                                .padding(vertical = 20.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Text(
                                "Could not load the room info",
                                color = MirrorArt.TextSoft,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                            InfoRetryPill {
                                scope.launch { refreshMeta() }
                            }
                        }
                    }
                    meta == null -> InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                        Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            InfoPendingNotice("Loading room controls…")
                        }
                    }
                    else -> meta?.let { m ->
                        InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp), cornerRadius = if (isGroup) 24.dp else 14.dp) {
                            // Group watermark presets; direct chats expose the same action above.
                            if (isGroup) InfoPressableRow {
                                if (isMuted) {
                                    MirrorLucideIcon("LVolumeX", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
                                } else {
                                    MirrorLucideIcon("LBell", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                                }
                                Spacer(Modifier.width(12.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(
                                        if (isMuted) "Notifications muted" else "Mute notifications",
                                        color = MirrorArt.Text,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Medium,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                    if (isMuted && mutedUntilIso != null) {
                                        Text(
                                            "until ${infoListStamp(mutedUntilIso)}",
                                            color = MirrorArt.Faint,
                                            fontSize = 11.sp,
                                        )
                                    }
                                }
                                if (isMuted) {
                                    InfoGlassChip(text = "Unmute", amber = true, enabled = !mutePending) { doMute(null) }
                                } else {
                                    Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                        for (preset in listOf("8h", "1w", "always")) {
                                            InfoGlassChip(
                                                text = if (preset == "always") "Always" else preset,
                                                enabled = !mutePending,
                                            ) { doMute(preset) }
                                        }
                                    }
                                }
                            }

                            // b. DISAPPEARING - tap-to-commit TTL stops
                            InfoPressableRow {
                                Row(Modifier.fillMaxWidth()) {
                                    MirrorLucideIcon(
                                        "LTimer",
                                        tint = if (m.ttlSeconds > 0) MirrorArt.Accent2 else MirrorArt.Faint,
                                        modifier = Modifier.size(16.dp),
                                    )
                                    Spacer(Modifier.width(12.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            "Disappearing messages",
                                            color = MirrorArt.Text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            if (m.ttlSeconds > 0) "New messages vanish after ${infoTtlLong(m.ttlSeconds)}" else "Messages stay in the chat",
                                            color = MirrorArt.Faint,
                                            fontSize = 11.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                    }
                                    InfoStatePill(infoTtlLabel(m.ttlSeconds), m.ttlSeconds > 0)
                                    Spacer(Modifier.width(6.dp))
                                    val ttlInteraction = remember { MutableInteractionSource() }
                                    Box(
                                        Modifier
                                            .size(48.dp)
                                            .clip(RoundedCornerShape(14.dp))
                                            .background(BotanicalChrome.field)
                                            .clickable(interactionSource = ttlInteraction, indication = null, role = Role.Button) { ttlOpen = !ttlOpen },
                                        contentAlignment = Alignment.Center,
                                    ) {
                                        MirrorLucideIcon(
                                            "LChevronDown",
                                            tint = MirrorArt.TextSoft,
                                            modifier = Modifier
                                                .size(16.dp)
                                                .graphicsLayerRotation(if (ttlOpen) 180f else 0f),
                                            description = if (ttlOpen) "Hide disappearing-message options" else "Show disappearing-message options",
                                        )
                                    }
                                }
                                if (ttlOpen) {
                                    if (m.roomTimerReview == null) {
                                        Text("The timer isn’t available on this server.", color = MirrorArt.TextSoft, fontSize = 12.sp)
                                    } else {
                                        InfoTtlStrip(current = m.ttlSeconds, pending = ttlPending, onCommit = ::commitTtl)
                                    }
                                }
                            }

                            if (isGroup) {
                                InfoToggleRow(
                                    icon = "LShieldCheck", title = "Screen privacy",
                                    description = if (privacyBusy || privacyUnconfirmed || personalPrivacy.pending || personalPrivacy.on == null)
                                        "Protection stays on until the setting is confirmed" else "Blocks screenshots and hides previews in recent apps on this device",
                                    checked = myPrivacyLocal ?: personalPrivacy.on ?: true,
                                    enabled = !privacyBusy, onCheckedChange = ::setMyScreenPrivacy,
                                )
                            }

                            if (personalPrivacy.unreadable) {
                                InfoGlassCard(modifier = Modifier.fillMaxWidth(), cornerRadius = 14.dp) {
                                    Row(
                                        Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
                                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                                    ) {
                                        MirrorLucideIcon("LShieldCheck", tint = MaterialTheme.colorScheme.error,
                                            modifier = Modifier.size(16.dp))
                                        Text("Saved screen-security choices could not be read. Protection remains on.",
                                            color = BotanicalChrome.text, fontSize = 12.sp)
                                    }
                                }
                            }
                            if (personalPrivacy.pending) {
                                InfoGlassChip(
                                    text = "Retry screen-security sync",
                                    enabled = !privacyBusy,
                                    amber = true,
                                    onClick = { changeScreenPrivacy(personalPrivacy.on ?: true, personal = true, retry = true) },
                                )
                            }

                            if (conversation?.isSelf != true && !conversationId.startsWith("s_")) {
                                InfoToggleRow(
                                    icon = "LShieldCheck", title = "Screen security for everyone",
                                    description = "Applies screen protection to every member of this chat",
                                    checked = everyonePrivacyLocal ?: m.screenPrivacy, enabled = !privacyBusy,
                                    onCheckedChange = { setEveryoneScreenPrivacy(it, m.screenPrivacy) },
                                )
                            }

                            // e. SLOW MODE (groups only)
                            if (isGroup) {
                                InfoPressableRow {
                                    Row(Modifier.fillMaxWidth()) {
                                        MirrorLucideIcon(
                                            "LGauge",
                                            tint = if (m.slowModeSeconds > 0) MirrorArt.Accent2 else MirrorArt.Faint,
                                            modifier = Modifier.size(16.dp),
                                        )
                                        Spacer(Modifier.width(12.dp))
                                        Column(Modifier.weight(1f)) {
                                            Text(
                                                "Slow mode",
                                                color = MirrorArt.Text,
                                                fontSize = 14.sp,
                                                fontWeight = FontWeight.Medium,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            Text(
                                                when {
                                                    m.slowModeSeconds > 0 && m.isAdmin ->
                                                        "Members can send once every ${infoSlowLong(m.slowModeSeconds)}"
                                                    m.slowModeSeconds > 0 ->
                                                        "You can send once every ${infoSlowLong(m.slowModeSeconds)}"
                                                    m.isAdmin -> "Limit how often members can send"
                                                    else -> "Everyone can send freely"
                                                },
                                                color = MirrorArt.Faint,
                                                fontSize = 11.sp,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                        }
                                        InfoStatePill(infoSlowLabel(m.slowModeSeconds), m.slowModeSeconds > 0)
                                        if (m.isAdmin) {
                                            Spacer(Modifier.width(6.dp))
                                            val slowInteraction = remember { MutableInteractionSource() }
                                            Box(
                                                Modifier
                                                    .size(48.dp)
                                                    .clip(RoundedCornerShape(14.dp))
                                                    .background(BotanicalChrome.field)
                                                    .clickable(interactionSource = slowInteraction, indication = null, role = Role.Button) { slowOpen = !slowOpen },
                                                contentAlignment = Alignment.Center,
                                            ) {
                                                MirrorLucideIcon(
                                                    "LChevronDown",
                                                    tint = MirrorArt.TextSoft,
                                                    modifier = Modifier
                                                        .size(16.dp)
                                                        .graphicsLayerRotation(if (slowOpen) 180f else 0f),
                                                    description = if (slowOpen) "Hide slow-mode options" else "Show slow-mode options",
                                                )
                                            }
                                        }
                                    }
                                    if (slowOpen && m.isAdmin) {
                                        InfoSlowStrip(current = m.slowModeSeconds, pending = slowPending, onCommit = { commitSlowMode(it, m.slowModeSeconds) })
                                    }
                                }
                            }

                            // f. CHAT STREAK - honest read-only row (web truth)
                            InfoStreakRow(meta = m)

                            // g. CHAT THEME - per-conversation wallpaper/tint
                            InfoPressableRow {
                                Row(Modifier.fillMaxWidth()) {
                                    MirrorLucideIcon("LPalette", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(12.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            "Chat theme",
                                            color = MirrorArt.Text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            themeSummary,
                                            color = MirrorArt.Faint,
                                            fontSize = 11.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                    }
                                    InfoGlassChip(
                                        text = if (themeOpen) "Close" else "Customize",
                                        amber = true,
                                    ) { if (!themeBusy) themeOpen = !themeOpen }
                                }
                                if (themeOpen) {
                                    if (themeBusy) Text("Confirming chat theme…", color = BotanicalChrome.text, fontSize = 12.sp)
                                    if (themeBasis?.unconfirmed == true) {
                                        androidx.compose.material3.TextButton(enabled = !themeBusy, onClick = ::recoverTheme) {
                                            Text("Confirm earlier change")
                                        }
                                    }
                                    themeError?.let { message ->
                                        Text(message, color = BotanicalChrome.text, fontSize = 12.sp)
                                        androidx.compose.material3.TextButton(enabled = !themeBusy, onClick = { themeReviewAttempt++ }) {
                                            Text("Refresh current choice")
                                        }
                                    }
                                    InfoThemePicker(
                                        review = themeBasis,
                                        globalWallpaper = globalWallpaper,
                                        confirmed = themeBasis != null,
                                        enabled = themeBasis?.unconfirmed == false && !themeBusy,
                                        onCommit = ::commitTheme,
                                        onCompare = onCompareTheme,
                                    )
                                }
                            }

                            if (m.isAdmin && conversationId.startsWith("g_")) {
                                androidx.compose.material3.TextButton(enabled = !broadcastPending,
                                    onClick = { broadcastReview = m.broadcastMode }) {
                                    Text(if (m.broadcastMode) "Turn off announcement mode" else "Turn on announcement mode")
                                }
                            }

                            // h. INVITE LINK (groups + admin only)
                            if (m.isAdmin) {
                                InfoPressableRow {
                                    MirrorLucideIcon("LUsers", tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(12.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            "Invite link",
                                            color = BotanicalChrome.text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            if (m.inviteCode != null) "Code ${m.inviteCode}" else "No active link yet",
                                            color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
                                            fontSize = 11.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                    }
                                    val inviteInteraction = remember { MutableInteractionSource() }
                                    val invitePressed by inviteInteraction.collectIsPressedAsState()
                                    Row(
                                        Modifier
                                            .heightIn(min = 48.dp)
                                            .clip(CircleShape)
                                            .background(BotanicalChrome.accent.copy(alpha = if (invitePressed) 0.22f else 0.12f))
                                            .clickable(
                                                interactionSource = inviteInteraction,
                                                indication = null,
                                                enabled = !invitePending,
                                                role = Role.Button,
                                            ) {
                                                val code = m.inviteCode
                                                if (code != null) copyInvite(code) else changeInvite()
                                            }
                                            .padding(horizontal = 10.dp, vertical = 5.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                                    ) {
                                        if (invitePending) {
                                            InfoSpinner(BotanicalChrome.accent, Modifier.size(14.dp))
                                        } else {
                                            MirrorLucideIcon("LCopy", tint = BotanicalChrome.accent, modifier = Modifier.size(14.dp))
                                        }
                                        Text(
                                            when {
                                                invitePending -> "Creating…"
                                                m.inviteCode != null -> "Copy"
                                                else -> "Create"
                                            },
                                            color = BotanicalChrome.accent,
                                            fontSize = 11.sp,
                                            fontWeight = FontWeight.Bold,
                                        )
                                    }
                                }
                            }

                            if (m.isAdmin && conversationId.startsWith("g_")) {
                                m.inviteCode?.let { reviewed ->
                                    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), horizontalArrangement = Arrangement.End) {
                                        androidx.compose.material3.TextButton(enabled = !invitePending, onClick = { changeInvite(reviewed) }) {
                                            Text("Replace link")
                                        }
                                        androidx.compose.material3.TextButton(enabled = !invitePending, onClick = { reviewedInviteRevocation = reviewed }) {
                                            Text("Disable link")
                                        }
                                    }
                                }
                            }

                            // i. ADD MEMBERS (groups + admin only)
                            if (m.isAdmin) {
                                InfoPressableRow(onClick = { addOpen = true }) {
                                    MirrorLucideIcon("LUserRoundPlus", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(12.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            "Add members",
                                            color = MirrorArt.Text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            "From the Pulse directory",
                                            color = MirrorArt.Faint,
                                            fontSize = 11.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                    }
                                    MirrorLucideIcon("LChevronRight", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                                }
                            }

                            // j. MANAGE GROUP (groups)
                            if (isGroup) {
                                InfoPressableRow(onClick = onOpenManager) {
                                    MirrorLucideIcon("LUsers", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(12.dp))
                                    Text(
                                        "Manage group - roles, webhooks, more",
                                        color = MirrorArt.Text,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Medium,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                        modifier = Modifier.weight(1f),
                                    )
                                    MirrorLucideIcon("LChevronRight", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                                }
                            }

                            // k. LEAVE CHANNEL (channels only, two-tap confirm + last-admin guard)
                            if (isChannel) {
                                InfoPressableRow(
                                    onClick = {
                                        if (m.isAdmin && adminCount <= 1) {
                                            showNote(
                                                "You are the last admin - promote another admin (\"Make admin\") before leaving.",
                                                true,
                                            )
                                            return@InfoPressableRow
                                        }
                                        tapConfirm("leave", viewerId) { leaveChannel() }
                                    },
                                    idleBackground = if (leaveArmed) InfoInk.Rose10 else Color.Transparent,
                                ) {
                                    MirrorLucideIcon("LLogOut", tint = MirrorArt.Red, modifier = Modifier.size(16.dp))
                                    Spacer(Modifier.width(12.dp))
                                    Column(Modifier.weight(1f)) {
                                        Text(
                                            if (leaveArmed) "Tap again to leave" else "Leave channel",
                                            color = if (leaveArmed) InfoInk.Rose else MirrorArt.Text,
                                            fontSize = 14.sp,
                                            fontWeight = FontWeight.Medium,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                        Text(
                                            when {
                                                m.isAdmin && adminCount <= 1 -> "You stay until another admin exists"
                                                m.isAdmin -> "Another admin will keep the channel running"
                                                else -> "You will stop receiving this channel"
                                            },
                                            color = MirrorArt.Faint,
                                            fontSize = 11.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                        )
                                    }
                                    if (leavingChannel) {
                                        InfoSpinner(MirrorArt.Red, Modifier.size(16.dp))
                                    }
                                }
                            }
                        }
                    }
                }

                // AUTOMATIONS section (R39) - rows + honest management
                Spacer(Modifier.height(16.dp))
                InfoSectionLabel(
                    if (!automationsLoaded || automationsError != null) "AUTOMATIONS" else "AUTOMATIONS · ${automations.size}",
                    Modifier.padding(start = 8.dp, end = 8.dp, bottom = 6.dp),
                )
                InfoAutomationsSection(
                    isAdmin = meta?.isAdmin == true,
                    rows = automations,
                    busy = automationsBusy,
                    loadError = automationsError,
                    onRetry = { scope.launch { refreshAutomations() } },
                    onToggle = { row, enabled -> changeAutomation({ repository.setAutomationEnabled(row.id, enabled) }, ::applyAutomation).map { Unit } },
                    onDelete = { row -> changeAutomation({ repository.deleteAutomation(row.id) }) { automations = automations.filterNot { it.id == row.id } } },
                    loading = automationsLoading && automations.isEmpty(),
                    onOpenCreate = { createOpen = true },
                    onOpenEdit = { editTarget = it },
                )

                if (!isGroup && peerId != null && peerId != viewerId) {
                    AnuxeveDmDeletionPanel(repository,viewerId,conversationId,onLeft,onDismiss)
                }

                // ENCRYPTION section (DMs only)
                if (!isGroup && peerId != null) {
                    Spacer(Modifier.height(16.dp))
                    InfoSectionLabel("ACCOUNT COMPARISON", Modifier.padding(start = 8.dp, end = 8.dp, bottom = 6.dp))
                    InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                        InfoPressableRow(onClick = { safetyOpen = true }) {
                            MirrorLucideIcon(
                                "LShieldCheck",
                                tint = if (safetyRow?.peerId == peerId && safetyRow?.verified == true) MirrorArt.Accent2 else MirrorArt.Faint,
                                modifier = Modifier.size(16.dp),
                            )
                            Spacer(Modifier.width(12.dp))
                            Column(Modifier.weight(1f)) {
                                Text(
                                    "Safety number",
                                    color = MirrorArt.Text,
                                    fontSize = 14.sp,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                Text(
                                    "Tap to compare with your contact",
                                    color = MirrorArt.Faint,
                                    fontSize = 11.sp,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                            if (safetyRow?.peerId == peerId && safetyRow?.verified == true) {
                                Row(
                                    Modifier
                                        .clip(CircleShape)
                                        .background(InfoInk.AmberSoft)
                                        .padding(horizontal = 8.dp, vertical = 3.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(4.dp),
                                ) {
                                    MirrorLucideIcon("LBadgeCheck", tint = MirrorArt.Accent2, modifier = Modifier.size(12.dp))
                                    Text(
                                        "Comparison marked",
                                        color = MirrorArt.Accent2,
                                        fontSize = 10.sp,
                                        fontWeight = FontWeight.Bold,
                                    )
                                }
                            } else {
                                InfoStatePill("Unverified", amber = true)
                            }
                        }
                    }
                }

                // MEMBERS / SUBSCRIBERS section
                Spacer(Modifier.height(16.dp))
                InfoSectionLabel(
                    buildString {
                        append(if (isChannel) "SUBSCRIBERS" else "MEMBERS")
                        if (conversation != null) append(" · ${members.size}")
                    },
                    Modifier.padding(start = 8.dp, end = 8.dp, bottom = 6.dp),
                )
                InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                    if (conversation == null) {
                        Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            InfoPendingNotice(
                                if (metaFailed || statsEpoch == null) "Room members unavailable" else "Loading room members…",
                                unavailable = metaFailed || statsEpoch == null,
                            )
                        }
                    } else {
                        Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                            if (members.size > 8) {
                                InfoSearchField(
                                    query = memberFilter,
                                    placeholder = "Search members",
                                    onQuery = { memberFilter = it },
                                    onClear = { memberFilter = "" },
                                )
                                Spacer(Modifier.height(4.dp))
                            }
                            for (member in visibleMembers) {
                                val isMe = member.id == viewerId
                                val demoteArmed = armedId == member.id && armedKind == "demote"
                                val removeArmed = armedId == member.id && armedKind == "remove"
                                InfoMemberRow(
                                    member = member,
                                    isMe = isMe,
                                    online = presence.contains(member.id),
                                    isAdminViewer = meta?.isAdmin == true && isGroup &&
                                        (!conversationId.startsWith("g_") || member.role in setOf("admin", "member")),
                                    adminCount = adminCount,
                                    dirUser = directoryById[member.id],
                                    rolePending = rolePendingId != null,
                                    rolePendingHere = rolePendingId == member.id,
                                    demoteArmed = demoteArmed,
                                    removeArmed = removeArmed,
                                    onOpenUser = { onOpenUser(member.id) },
                                    onPromote = { changeReviewedMember(member.id, member.role, "admin") },
                                    onDemote = { tapConfirm("demote", member.id) { changeReviewedMember(member.id, member.role, "member") } },
                                    onRemove = { tapConfirm("remove", member.id) { changeReviewedMember(member.id, member.role, null) } },
                                )
                            }
                            if (visibleMembers.isEmpty() && members.isNotEmpty()) {
                                Row(
                                    Modifier.padding(horizontal = 8.dp, vertical = 12.dp),
                                    verticalAlignment = Alignment.CenterVertically,
                                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                                ) {
                                    MirrorLucideIcon("LSearchX", tint = MirrorArt.Faint, modifier = Modifier.size(14.dp))
                                    Text(
                                        "No members match \u201C${memberFilter.trim()}\u201D",
                                        color = MirrorArt.Faint,
                                        fontSize = 12.sp,
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }

        // add-members glass sub-view (slides over the page, web parity)
        if (addOpen) {
            InfoAddMembersOverlay(
                repository = repository,
                conversationId = conversationId,
                existingIds = members.map { it.id }.toSet(),
                directory = directory,
                directoryLoading = directory.isEmpty() && directoryFailed.not() && meta == null,
                directoryFailed = directoryFailed,
                onClose = { addOpen = false },
                onAdded = { count ->
                    metaTicket++
                    addOpen = false
                    showNote(
                        when (count) { 0 -> "Selected people are already members"; 1 -> "1 member added"; else -> "$count members added" },
                        false,
                    )
                    scope.launch {
                        refreshAll()
                        withContext(Dispatchers.Main) { onChanged() }
                    }
                },
            )
        }

        // safety-number sheet (DMs only)
        if (safetyOpen && peerId != null) {
            InfoSafetySheet(
                repository = repository,
                peerId = peerId,
                peerName = other?.name ?: title,
                peerColor = other?.color ?: directoryById[peerId]?.color,
                onDismiss = { safetyOpen = false },
                onMutated = {
                    scope.launch { refreshSafetyRow(peerId) }
                },
            )
        }

        // automation create sheet
        if (createOpen) {
            InfoAutomationCreateSheet(
                submit = { trigger, reply -> changeAutomation({ repository.createAutomation(conversationId, trigger, reply) }, ::applyAutomation) },
                onDismiss = { createOpen = false },
                onCreated = { createOpen = false },
            )
        }

        // automation edit sheet
        val editRow = editTarget
        if (editRow != null) {
            InfoAutomationEditSheet(
                submit = { trigger -> changeAutomation({ repository.setAutomationTrigger(editRow.id, trigger) }, ::applyAutomation) },
                automation = editRow,
                onDismiss = { editTarget = null },
                onSaved = { editTarget = null },
            )
        }
    }
}

@Composable
private fun InfoReferenceAction(icon: String, title: String, subtitle: String, onClick: () -> Unit) {
    Row(Modifier.fillMaxWidth().clickable(role = Role.Button, onClick = onClick)
        .heightIn(min = 52.dp).padding(horizontal = 13.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(32.dp).clip(RoundedCornerShape(10.dp)).background(BotanicalChrome.pressedSurface),
            contentAlignment = Alignment.Center) {
            MirrorLucideIcon(icon, tint = BotanicalChrome.accent, modifier = Modifier.size(18.dp))
        }
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(title, color = BotanicalChrome.text, fontSize = 15.sp, fontWeight = FontWeight.Medium)
            Text(subtitle, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp)
        }
        MirrorLucideIcon("LChevronRight", tint = BotanicalChrome.muted, modifier = Modifier.size(14.dp))
    }
}

/** Reserve a real reachable body before a scaled status notice can occupy the page. */
@Composable
private fun InfoRoomViewport(
    modifier: Modifier,
    chrome: @Composable () -> Unit,
    notice: (@Composable () -> Unit)?,
    body: @Composable (Boolean) -> Unit,
) {
    SubcomposeLayout(modifier) { bounds -> measureInfoRoomViewport(bounds, chrome, notice, body) }
}

private enum class InfoRoomViewportSlot { Chrome, Notice, Body }

private fun SubcomposeMeasureScope.measureInfoRoomViewport(
    bounds: Constraints,
    chrome: @Composable () -> Unit,
    notice: (@Composable () -> Unit)?,
    body: @Composable (Boolean) -> Unit,
): MeasureResult {
    val available = bounds.maxHeight
    val width = bounds.maxWidth
    val chromePlace = subcompose(InfoRoomViewportSlot.Chrome, chrome).single()
        .measure(Constraints(maxWidth = width, maxHeight = available))
    val remaining = available - chromePlace.height
    val minimumBody = 48.dp.roundToPx()
    val notePlace = if (remaining > minimumBody && notice != null) {
        subcompose(InfoRoomViewportSlot.Notice, notice).single()
            .measure(Constraints(maxWidth = width, maxHeight = remaining))
    } else null
    val pinned = notePlace?.takeIf { it.height <= remaining - minimumBody }
    val noticeInScroll = notice != null && pinned == null
    val bodyTop = chromePlace.height + (pinned?.height ?: 0)
    val bodyPlace = subcompose(InfoRoomViewportSlot.Body) { body(noticeInScroll) }.single()
        .measure(Constraints.fixed(width, available - bodyTop))
    return layout(width, available) {
        chromePlace.placeRelative(0, 0)
        pinned?.placeRelative(0, chromePlace.height)
        bodyPlace.placeRelative(0, bodyTop)
    }
}

@Composable
private fun InfoRoomHeaderFrame(hasOptions: Boolean, content: @Composable RowScope.(Boolean) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().height(48.dp)) {
        val targetPx = with(LocalDensity.current) { 48.dp.roundToPx() }
        val required = targetPx * if (hasOptions) 2 else 1
        val gutter = with(LocalDensity.current) {
            minOf(8.dp.roundToPx(), (constraints.maxWidth - required).coerceAtLeast(0) / 2).toDp()
        }
        val scrollHeader = hasOptions && constraints.maxWidth < required
        val scroll = if (scrollHeader) Modifier.horizontalScroll(rememberScrollState()) else Modifier
        Row(
            Modifier.fillMaxWidth().padding(horizontal = gutter).then(scroll),
            verticalAlignment = Alignment.CenterVertically,
        ) { content(scrollHeader) }
    }
}

@Composable
private fun InfoRoomNotice(note: String, error: Boolean, horizontalPadding: Dp = 14.dp) {
    Text(
        note,
        color = if (error) InfoInk.Rose else MirrorArt.Accent2,
        fontSize = 11.5.sp,
        fontWeight = FontWeight.SemiBold,
        modifier = Modifier.fillMaxWidth().padding(horizontal = horizontalPadding, vertical = 2.dp)
            .semantics { liveRegion = LiveRegionMode.Polite },
    )
}

private data class InfoPhotoRailLayout(val gutter: Dp, val scrollPreview: Boolean)

private fun infoPhotoRailLayout(widthPx: Int, density: Density): InfoPhotoRailLayout = with(density) {
    val target = 48.dp.roundToPx()
    val gutter = minOf(9.dp.roundToPx(), (widthPx - target).coerceAtLeast(0) / 2)
    val content = widthPx - 2 * gutter
    InfoPhotoRailLayout(gutter.toDp(), scrollPreview = content < 4 * target + 3 * 5.dp.roundToPx())
}

private fun infoPhotoHeight(viewportHeightPx: Int, normal: Dp, density: Density): Dp = with(density) {
    if (viewportHeightPx < 0) normal else viewportHeightPx.toDp().coerceIn(48.dp, normal)
}

@Composable
private fun InfoSharedPhotos(
    photos: List<Message>?, contact: Boolean, roomyContact: Boolean,
    viewportHeightPx: Int, onOpen: (Message) -> Unit,
) {
    val density = LocalDensity.current
    var expanded by remember { mutableStateOf(false) }
    val canExpand = (photos?.size ?: 0) > 4
    // Only compact a static title; an expandable gallery still has a full hit row.
    val compactTitle = roomyContact && !canExpand
    InfoGlassCard(Modifier.fillMaxWidth(), cornerRadius = ReferenceMeasure.contactRadius) {
        Row(
            Modifier.fillMaxWidth().then(
                if (canExpand) Modifier.clickable(role = Role.Button, onClickLabel = if (expanded) "Collapse photos" else "Show all photos") {
                    expanded = !expanded
                } else Modifier,
            ).then(if (canExpand) Modifier.heightIn(min = 48.dp) else Modifier)
                .padding(horizontal = 13.dp, vertical = if (compactTitle) 9.dp else 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(if (contact) "Media and photos" else "Shared photos", color = BotanicalChrome.text, fontSize = 15.sp,
                lineHeight = 20.sp,
                fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f).semantics { heading() })
            if (canExpand) {
                MirrorLucideIcon(if (expanded) "LChevronDown" else "LChevronRight",
                    tint = BotanicalChrome.muted, modifier = Modifier.size(15.dp))
            }
        }
        if (photos.isNullOrEmpty()) {
            Text(if (photos == null) "Shared photos unavailable" else "No photos in loaded history",
                color = BotanicalChrome.muted, fontSize = 12.sp,
                modifier = Modifier.padding(start = 10.dp, end = 10.dp, bottom = 12.dp))
        } else {
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                if (!expanded || !canExpand) {
                    val rail = infoPhotoRailLayout(constraints.maxWidth, density)
                    val photoHeight = infoPhotoHeight(viewportHeightPx, if (contact) 110.dp else 80.dp, density)
                    val railScroll = if (rail.scrollPreview) Modifier.horizontalScroll(rememberScrollState()) else Modifier
                    Row(
                        Modifier.fillMaxWidth().padding(start = rail.gutter, end = rail.gutter, bottom = 9.dp)
                            .then(railScroll),
                        horizontalArrangement = Arrangement.spacedBy(5.dp),
                    ) {
                        photos.take(4).forEachIndexed { index, photo ->
                            val remaining = if (index == 3 && canExpand) photos.size - index else 0
                            val tileWidth = if (rail.scrollPreview) Modifier.width(48.dp) else Modifier.weight(1f)
                            InfoPhotoTile(photo, tileWidth.height(photoHeight), index, photos.size, remaining) {
                                if (remaining > 0) expanded = true else onOpen(photo)
                            }
                        }
                        if (!rail.scrollPreview) {
                            repeat((4 - photos.size).coerceAtLeast(0)) { Spacer(Modifier.weight(1f)) }
                        }
                    }
                } else {
                    val height = infoPhotoHeight(viewportHeightPx, 80.dp, density)
                    val gutter = with(density) {
                        minOf(7.dp.roundToPx(), (constraints.maxWidth - 48.dp.roundToPx()).coerceAtLeast(0) / 2).toDp()
                    }
                    val width = (maxWidth - gutter * 2).coerceIn(48.dp, 80.dp)
                    androidx.compose.foundation.lazy.LazyRow(
                        contentPadding = androidx.compose.foundation.layout.PaddingValues(start = gutter, end = gutter, bottom = 7.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        items(photos.size, key = { photos[it].id }) { index ->
                            val photo = photos[index]
                            InfoPhotoTile(photo, Modifier.size(width, height), index, photos.size) { onOpen(photo) }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun InfoPhotoTile(message: Message, modifier: Modifier, index: Int, total: Int, remaining: Int = 0, onClick: () -> Unit) {
    val photoPolicy = app.pulse.ui.media.LocalChatPhotoDownload.current
    val network = app.pulse.ui.media.LocalChatUnmetered.current
    val label = if (remaining > 0) "Show $remaining more photos" else "Open shared photo"
    Box(
        modifier.clip(RoundedCornerShape(10.dp)).background(BotanicalChrome.field)
            .clickable(role = Role.Button, onClick = onClick)
            .semantics {
                contentDescription = label
                if (remaining == 0) stateDescription = "Photo ${index + 1} of $total"
            },
        contentAlignment = Alignment.Center,
    ) {
        MirrorLucideIcon("LImage", tint = BotanicalChrome.muted, modifier = Modifier.size(17.dp))
        if (photoPolicy == "any" || (photoPolicy == "unmetered" && network.eligible)) {
            key(message.id, network.revision.takeIf { photoPolicy == "unmetered" }) {
                app.pulse.feature.chat.ReviewedChatPhoto(
                    message, photoPolicy == "unmetered", {}, "Shared photo",
                    androidx.compose.ui.layout.ContentScale.Crop, Modifier.fillMaxSize().clearAndSetSemantics {},
                )
            }
        }
        if (remaining > 0) {
            Box(Modifier.fillMaxSize().background(Color(0x9E15100E)), contentAlignment = Alignment.Center) {
                Text("+$remaining", color = Color.White, fontSize = 17.sp, fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.clearAndSetSemantics {})
            }
        }
    }
}

@Composable
private fun InfoStatTile(label: String, value: Int?, modifier: Modifier = Modifier, horizontal: Boolean = false) {
    val ink = BotanicalChrome.text
    val secondary = BotanicalChrome.muted
    val number = value?.toString() ?: "—"
    val bounds = modifier.clearAndSetSemantics { contentDescription = "$label: ${value?.toString() ?: "not available"}" }
        .padding(horizontal = 13.dp, vertical = 7.dp)
    if (horizontal) {
        Row(bounds, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(label, color = secondary, fontSize = 13.sp, modifier = Modifier.weight(1f))
            Text(number, color = ink, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
        }
    } else {
        Column(bounds, verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(number, color = ink, fontSize = 19.sp, lineHeight = 23.sp, fontWeight = FontWeight.SemiBold)
            Text(label, color = secondary, fontSize = 12.sp, lineHeight = 15.sp)
        }
    }
}

/** The 4 tap-to-commit TTL stops (web drag slider, native chip form). */
@Composable
private fun InfoTtlStrip(current: Int, pending: Boolean, onCommit: (Int) -> Unit) {
    val stops = listOf(0, 86_400, 604_800, 2_592_000)
    val selectedIdx = max(0, stops.indexOf(current))
    Row(
        Modifier
            .fillMaxWidth()
            .padding(top = 8.dp, bottom = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        stops.forEachIndexed { idx, stop ->
            val selected = idx == selectedIdx
            val interaction = remember(stop) { MutableInteractionSource() }
            Box(
                Modifier
                    .weight(1f)
                    .alpha(if (pending) 0.5f else 1f)
                    .heightIn(min = 48.dp)
                    .clip(CircleShape)
                    .background(if (selected) BotanicalChrome.accent.copy(alpha = 0.18f) else BotanicalChrome.field)
                    .then(
                        if (selected) Modifier.border(1.dp, BotanicalChrome.accent.copy(alpha = 0.45f), CircleShape) else Modifier,
                    )
                    .semantics { this.selected = selected }
                    .clickable(interactionSource = interaction, indication = null, enabled = !pending, role = Role.Button) { onCommit(stop) },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    infoTtlLabel(stop),
                    color = if (selected) BotanicalChrome.accent else BotanicalChrome.text,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}

/** The 6 slow-mode presets (web radiogroup, admin only). */
@Composable
private fun InfoSlowStrip(current: Int, pending: Boolean, onCommit: (Int) -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .padding(top = 10.dp, bottom = 4.dp, start = 4.dp, end = 4.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        INFO_SLOW_PRESETS.chunked(3).forEach { rowPresets ->
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                for (preset in rowPresets) {
                    val selected = current == preset.seconds
                    val interaction = remember(preset.seconds) { MutableInteractionSource() }
                    Box(
                        Modifier
                            .weight(1f)
                            .alpha(if (pending) 0.5f else 1f)
                            .heightIn(min = 48.dp)
                            .clip(CircleShape)
                            .background(if (selected) BotanicalChrome.accent else BotanicalChrome.field)
                            .semantics { this.selected = selected }
                            .clickable(interactionSource = interaction, indication = null, enabled = !pending, role = Role.Button) {
                                onCommit(preset.seconds)
                            },
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(
                            preset.label,
                            color = if (selected) app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent) else BotanicalChrome.text,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
            }
        }
    }
}

/** Chat streak row - honest read-only state (web parity, no action). */
@Composable
private fun InfoStreakRow(meta: GroupMeta?) {
    val dead = meta?.deadStreakCount ?: 0
    val lost = meta?.lostStreakCount ?: 0
    val mine = meta?.myStreakCount ?: 0
    val best = meta?.myStreakBest ?: 0
    val lostBest = meta?.lostStreakBest ?: 0
    InfoPressableRow {
        when {
            dead > 0 -> MirrorLucideIcon("LHourglass", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
            lost > 0 -> MirrorLucideIcon("LFlame", tint = InfoInk.Rose, modifier = Modifier.size(16.dp))
            mine > 0 -> MirrorLucideIcon("LFlame", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
            else -> MirrorLucideIcon("LFlame", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
        }
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(
                "Chat streak",
                color = MirrorArt.Text,
                fontSize = 14.sp,
                fontWeight = FontWeight.Medium,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            when {
                dead > 0 -> Text(
                    "$dead-day streak ends tonight - say something",
                    color = MirrorArt.Accent2,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                lost > 0 -> Text(
                    "$lost-day streak lost · best $lostBest - start a new one",
                    color = MirrorArt.Faint,
                    fontSize = 11.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                mine > 0 -> Text(
                    "$mine-day streak · best $best",
                    color = MirrorArt.Faint,
                    fontSize = 11.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                else -> Text(
                    "No active streak yet",
                    color = MirrorArt.Faint,
                    fontSize = 11.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

/** Fit the available width and current text scale instead of squeezing six circles into a row. */
@Composable
private fun InfoChoiceGrid(tokens: List<String>, content: @Composable (String) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().selectableGroup()) {
        val fontScale = androidx.compose.ui.platform.LocalDensity.current.fontScale
        val card = 80.dp * fontScale.coerceAtLeast(1f)
        val columns = ((maxWidth + 6.dp) / (card + 6.dp)).toInt().coerceIn(1, tokens.size)
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            tokens.chunked(columns).forEach { row ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    row.forEach { token -> Box(Modifier.weight(1f)) { content(token) } }
                    repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

/** Per-conversation wallpaper/tint picker (web ConvThemePicker). */
@Composable
private fun InfoThemePicker(
    review: app.pulse.domain.model.ConvThemeReview?,
    globalWallpaper: String?,
    confirmed: Boolean,
    enabled: Boolean,
    onCommit: (ConvTheme?, ConvThemeReview, () -> Boolean, (Boolean) -> Unit) -> Boolean,
    onCompare: ((MirrorThemeComparisonDraft) -> Unit)?,
) {
    data class Draft(val value: ConvTheme?, val basis: ConvThemeReview)
    var draft by remember { mutableStateOf<Draft?>(null) }
    val latestReview by rememberUpdatedState(review)
    val latestEnabled by rememberUpdatedState(enabled)
    val commit by rememberUpdatedState(onCommit)
    val mounted = remember { java.util.concurrent.atomic.AtomicBoolean(true) }
    androidx.compose.runtime.DisposableEffect(mounted) { onDispose { mounted.set(false) } }
    fun isSameDraft(choice: Draft) = mounted.get() && draft === choice
    fun matchesBasis(choice: Draft) = isSameDraft(choice) && choice.basis == latestReview
    fun canSave(choice: Draft) = latestEnabled && matchesBasis(choice)
    fun save(choice: Draft, maySubmit: () -> Boolean, settled: (Boolean) -> Unit): Boolean {
        if (!canSave(choice) || !maySubmit()) return false
        // The coroutine checks the same draft again even though its own
        // action intentionally disables the editor during the request.
        return commit(choice.value, choice.basis, { matchesBasis(choice) && maySubmit() }, settled)
    }
    // A server refresh may replace the basis; do not convert an old preview into a new write.
    val override = if (draft != null) draft?.value else review?.value
    val effectiveWallpaper = override?.wallpaper ?: globalWallpaper ?: "none"
    val stale = draft?.let { it.basis != review } == true
    fun preview(value: ConvTheme?) {
        val basis = review ?: return
        if (!enabled) return
        draft = if (basis.value == value) null else Draft(value, basis)
    }
    LaunchedEffect(review?.value, enabled) {
        if (enabled && draft?.let { it.value == review?.value } == true) draft = null
    }
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val accent = BotanicalChrome.accent
    val stronger = app.pulse.ui.LocalPulseHighContrast.current
    Column(Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 6.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        val previewShape = RoundedCornerShape(16.dp)
        val previewPaint = illustratedRoomWash(effectiveWallpaper, override?.tint, accent)
        Column(Modifier.fillMaxWidth().clip(previewShape)
            .background(if (theme.isSeasonal) theme.pageBase(true) else MirrorArt.Bg)
            .drawBehind { drawMirrorRoomWash(previewPaint, showGrid = effectiveWallpaper != "none") }
            .border(1.dp, BotanicalChrome.border, previewShape)
            .padding(horizontal = 14.dp, vertical = 13.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Column(Modifier.background(MirrorArt.Bg.copy(alpha = 0.84f), RoundedCornerShape(10.dp)).padding(8.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Theme preview", color = BotanicalChrome.muted, fontSize = 11.sp)
                Text(infoWallpaperLabel(effectiveWallpaper) + (override?.tint?.let { " · " + infoTintLabel(it) } ?: ""),
                    color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                Text("Only you see this theme.", color = BotanicalChrome.text, fontSize = 12.sp)
            }
        }
        Column {
            InfoFormLabel("Illustrated themes", "")
            InfoChoiceGrid(IllustratedPaper.entries.map { it.name }) { name ->
                val scene = IllustratedPaper.valueOf(name)
                val choice = ConvTheme(wallpaper = scene.paper, tint = scene.tint)
                val selected = confirmed && override == choice
                val paint = illustratedRoomWash(scene.paper, scene.tint, accent)
                val shape = RoundedCornerShape(12.dp)
                Column(Modifier.fillMaxWidth().clip(shape)
                    .selectable(selected, enabled = enabled && !stale, role = Role.RadioButton) { preview(choice) }
                    .padding(3.dp), horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Box(Modifier.fillMaxWidth().height(94.dp).clip(shape)
                        .background(if (theme.isSeasonal) theme.pageBase(true) else MirrorArt.Bg)
                        .drawBehind { drawMirrorRoomWash(paint, showGrid = paint.paper != "none") }
                        .border(if (selected || stronger) 2.dp else 1.dp,
                            if (selected) accent else BotanicalChrome.border, shape),
                        contentAlignment = Alignment.Center) {
                        if (selected) Box(Modifier.size(22.dp).background(Color(0xE515171A), CircleShape),
                            contentAlignment = Alignment.Center) {
                            MirrorLucideIcon("LCheck", tint = Color.White, modifier = Modifier.size(14.dp))
                        }
                    }
                    Text(scene.title, color = if (selected) accent else BotanicalChrome.text, fontSize = 12.sp,
                        fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal, textAlign = TextAlign.Center)
                    Text(infoWallpaperLabel(scene.paper) + " · " + infoTintLabel(scene.tint),
                        color = BotanicalChrome.muted, fontSize = 11.sp, textAlign = TextAlign.Center)
                }
            }
            Text(if (stronger) "High contrast hides illustrations."
                else "Each pairs a wallpaper and tint. Change either to make it yours.",
                color = BotanicalChrome.muted, fontSize = 12.sp, modifier = Modifier.padding(4.dp))
        }
        Column {
            InfoFormLabel("Wallpaper", "")
            InfoChoiceGrid(INFO_WALLPAPERS) { token ->
                val chosen = confirmed && effectiveWallpaper == token
                val paint = illustratedRoomWash(token, override?.tint, accent)
                val shape = RoundedCornerShape(12.dp)
                Column(Modifier.fillMaxWidth().heightIn(min = 64.dp).clip(shape)
                    .selectable(selected = chosen, enabled = enabled && !stale, role = Role.RadioButton) {
                        if (override?.wallpaper != token) preview(ConvTheme(wallpaper = token, tint = override?.tint))
                    }.padding(3.dp), horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Box(Modifier.fillMaxWidth().height(42.dp).clip(shape)
                        .background(if (theme.isSeasonal) theme.pageBase(true) else MirrorArt.Bg)
                        .drawBehind { drawMirrorRoomWash(paint, showGrid = paint.paper != "none") }
                        .border(if (chosen || stronger) 2.dp else 1.dp,
                            if (chosen) accent else BotanicalChrome.border, shape),
                        contentAlignment = Alignment.Center) {
                        if (chosen) Box(Modifier.size(23.dp).background(Color(0xE515171A), CircleShape),
                            contentAlignment = Alignment.Center) {
                            MirrorLucideIcon("LCheck", tint = Color.White, modifier = Modifier.size(14.dp))
                        }
                    }
                    Text(infoWallpaperLabel(token), color = if (chosen) accent else BotanicalChrome.text, fontSize = 12.sp,
                        fontWeight = if (chosen) FontWeight.SemiBold else FontWeight.Normal, textAlign = TextAlign.Center)
                }
            }
            Text(if (!confirmed) "Current chat theme unavailable" else if (override != null) "Custom for this chat only" else "Following Appearance default · ${infoWallpaperLabel(globalWallpaper)}",
                color = BotanicalChrome.muted, fontSize = 12.sp, modifier = Modifier.padding(horizontal = 4.dp, vertical = 6.dp))
        }
        Column {
            InfoFormLabel("Tint", "")
            InfoChoiceGrid(listOf("none") + INFO_TINTS) { token ->
                val clear = token == "none"
                val chosen = confirmed && (if (clear) override?.tint == null else override?.tint == token)
                val fill = if (clear) BotanicalChrome.field else mirrorRoomWash(null, token, accent).top.copy(alpha = 1f)
                Column(Modifier.fillMaxWidth().heightIn(min = 58.dp).clip(RoundedCornerShape(12.dp))
                    .selectable(selected = chosen, enabled = enabled && !stale, role = Role.RadioButton) {
                        if (!chosen) {
                            if (clear) preview(override?.copy(tint = null))
                            else preview(ConvTheme(wallpaper = effectiveWallpaper, tint = token))
                        }
                    }.padding(3.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                    Box(Modifier.size(29.dp).background(fill, CircleShape)
                        .border(if (chosen || stronger) 2.dp else 1.dp, if (chosen) accent else BotanicalChrome.border, CircleShape),
                        contentAlignment = Alignment.Center) {
                        if (chosen || clear) MirrorLucideIcon(if (chosen) "LCheck" else "LX",
                            tint = if (clear) BotanicalChrome.text else app.pulse.ui.pulseInkOnAccent(fill),
                            modifier = Modifier.size(15.dp))
                    }
                    Text(if (clear) "No tint" else infoTintLabel(token), color = if (chosen) accent else BotanicalChrome.text,
                        fontSize = 12.sp, fontWeight = if (chosen) FontWeight.SemiBold else FontWeight.Normal, textAlign = TextAlign.Center)
                }
            }
        }
        if (override != null) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .heightIn(min = 44.dp)
                    .clip(CircleShape)
                    .background(MirrorArt.White7)
                    .border(1.dp, MirrorArt.Hairline, CircleShape)
                    .clickable(enabled = enabled && !stale, onClick = { preview(null) })
                    .padding(horizontal = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
            ) {
                MirrorLucideIcon("LRefreshCw", tint = MirrorArt.TextSoft, modifier = Modifier.size(16.dp))
                Text("Reset to default", color = MirrorArt.TextSoft, fontSize = 13.sp, fontWeight = FontWeight.Bold)
            }
        }
        draft?.let { choice ->
            if (stale) {
                Text("The saved theme changed. Compare it with your preview before saving.",
                    color = BotanicalChrome.text, fontSize = 12.sp)
                Text(review?.let {
                    val saved = it.value
                    if (saved == null) "Saved: Appearance default · " + infoWallpaperLabel(globalWallpaper)
                    else "Saved: " + infoWallpaperLabel(saved.wallpaper) +
                        (saved.tint?.let { tint -> " · " + infoTintLabel(tint) } ?: " · No tint")
                } ?: "The current saved theme still needs confirmation.",
                    color = BotanicalChrome.muted, fontSize = 12.sp)
            }
            androidx.compose.material3.TextButton(onClick = { draft = null }) { Text("Discard preview") }
            if (stale) {
                androidx.compose.material3.OutlinedButton(enabled = enabled, onClick = {
                    review?.let { latest -> draft = Draft(choice.value, latest) }
                }) { Text("Review against latest") }
            } else {
                if (onCompare != null) {
                    androidx.compose.material3.OutlinedButton(enabled = enabled, onClick = {
                        if (canSave(choice)) onCompare(MirrorThemeComparisonDraft(
                            value = choice.value,
                            canSave = { canSave(choice) },
                            canDiscard = { isSameDraft(choice) && latestEnabled },
                            save = { current, settled -> save(choice, current, settled) },
                            discard = {
                                if (!isSameDraft(choice) || !latestEnabled) false
                                else { draft = null; true }
                            },
                        ))
                    }) { Text("Compare in conversation") }
                }
                androidx.compose.material3.Button(enabled = enabled, onClick = {
                    save(choice, { true }, {})
                }) { Text("Save for this chat") }
            }
        }
    }
}

/**
 * Automations glass section: skeleton loading, honest empty states, rows with
 * enable switch + delete (admins) / static On-Off pill (members), and the
 * "New automation" affordance. Mutations land on the real /automations API
 * and refetch through [onRowsChanged].
 */
@Composable
private fun InfoAutomationsSection(
    isAdmin: Boolean,
    rows: List<Automation>,
    loading: Boolean,
    busy: Boolean,
    loadError: String?,
    onRetry: () -> Unit,
    onToggle: suspend (Automation, Boolean) -> Result<Unit>,
    onDelete: suspend (Automation) -> Result<Unit>,
    onOpenCreate: () -> Unit,
    onOpenEdit: (Automation) -> Unit,
) {
    val scope = rememberCoroutineScope()
    var busyRowId by remember { mutableStateOf<String?>(null) }
    var busyKind by remember { mutableStateOf("") }
    var errorText by remember { mutableStateOf("") }

    LaunchedEffect(errorText) {
        if (errorText.isNotEmpty()) {
            delay(2600)
            errorText = ""
        }
    }

    fun change(row: Automation, kind: String, operation: suspend () -> Result<Unit>) {
        if (busyRowId != null || busy) return
        busyRowId = row.id; busyKind = kind; errorText = ""
        scope.launch {
            try {
                operation().getOrThrow()
                currentCoroutineContext().ensureActive()
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) { errorText = error.message ?: "Could not change the automation"
            } finally { busyRowId = null; busyKind = "" }
        }
    }

    Column {
        InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
            when {
                loading -> {
                    Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        InfoPendingNotice("Loading room automations…")
                    }
                }
                loadError != null -> Column(Modifier.padding(12.dp)) {
                    Text(loadError, color = InfoInk.Rose, fontSize = 12.sp)
                    Text("Try again", color = MirrorArt.Accent2, modifier = Modifier.clickable(onClick = onRetry).padding(8.dp))
                }
                rows.isEmpty() -> {
                    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 16.dp)) {
                        Box(
                            Modifier
                                .size(36.dp)
                                .clip(RoundedCornerShape(12.dp))
                                .background(MirrorArt.White7),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LBot", tint = MirrorArt.Faint, modifier = Modifier.size(16.dp))
                        }
                        Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) {
                            Text(
                                if (isAdmin) "No automations yet" else "No automations here",
                                color = MirrorArt.TextSoft,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                            Text(
                                if (isAdmin) {
                                    "Add a keyword that fires an instant reply when a member sends it."
                                } else {
                                    "Only admins can manage automations."
                                },
                                color = MirrorArt.Faint,
                                fontSize = 11.sp,
                                lineHeight = 15.sp,
                                modifier = Modifier.padding(top = 2.dp),
                            )
                        }
                        if (isAdmin) {
                            val addInteraction = remember { MutableInteractionSource() }
                            Box(
                                Modifier
                                    .size(32.dp)
                                    .clip(CircleShape)
                                    .background(MirrorArt.White7)
                                    .clickable(interactionSource = addInteraction, indication = null, onClick = { if (!busy && busyRowId == null) onOpenCreate() }),
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon("LPlus", tint = MirrorArt.Accent2, modifier = Modifier.size(16.dp))
                            }
                        }
                    }
                }
                else -> {
                    Column(Modifier.fillMaxWidth().padding(6.dp)) {
                        for (row in rows) {
                            key(row.id) {
                                InfoAutomationRow(
                                    row = row,
                                    isAdmin = isAdmin,
                                    busy = busyRowId != null || busy,
                                    deletePending = busyRowId == row.id && busyKind == "delete",
                                    onToggle = { enabled -> change(row, "toggle") { onToggle(row, enabled) } },
                                    onDelete = { change(row, "delete") { onDelete(row) } },
                                    onEdit = { if (!busy && busyRowId == null) onOpenEdit(row) },
                                )
                            }
                        }
                        if (isAdmin) {
                            Row(
                                Modifier
                                    .fillMaxWidth()
                                    .padding(top = 4.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .clickable(onClick = { if (!busy && busyRowId == null) onOpenCreate() })
                                    .padding(horizontal = 12.dp, vertical = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(10.dp),
                            ) {
                                MirrorLucideIcon("LPlus", tint = MirrorArt.Accent2, modifier = Modifier.size(14.dp))
                                Text(
                                    "New automation",
                                    color = MirrorArt.Accent2,
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold,
                                )
                            }
                        }
                    }
                }
            }
        }
        if (errorText.isNotEmpty()) {
            Text(
                errorText,
                color = InfoInk.Rose,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier.padding(horizontal = 10.dp, vertical = 2.dp),
            )
        }
    }
}

/** Keep editable controls independent of the trigger title and readable
 * at large type; no icon's tap overlaps an adjacent rule action. */
@Composable
private fun InfoAutomationRow(
    row: Automation,
    isAdmin: Boolean,
    busy: Boolean,
    deletePending: Boolean,
    onToggle: (Boolean) -> Unit,
    onDelete: () -> Unit,
    onEdit: () -> Unit,
) {
    Column(Modifier.fillMaxWidth().padding(horizontal = 9.dp, vertical = 7.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
            Box(Modifier.size(34.dp).clip(RoundedCornerShape(11.dp)).background(BotanicalChrome.field),
                contentAlignment = Alignment.Center) {
                MirrorLucideIcon("LZap", tint = if (row.enabled) BotanicalChrome.accent else BotanicalChrome.muted,
                    modifier = Modifier.size(17.dp))
            }
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(row.trigger, color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 19.sp,
                    fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis)
                Text(row.reply, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp,
                    maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            if (!isAdmin) InfoStatePill(if (row.enabled) "On" else "Off", row.enabled)
        }
        Text(buildString {
            append(row.hits); append(if (row.hits == 1L) " hit" else " hits")
            row.lastFiredAtIso?.let { append(" · last "); append(infoListStamp(it)) }
            row.createdByName?.let { append(" · by "); append(it) }
        }, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp)
        if (isAdmin) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp),
                verticalAlignment = Alignment.CenterVertically) {
                InfoSwitch(checked = row.enabled, label = "Enable automation ${row.trigger}", onCheckedChange = onToggle, enabled = !busy)
                Spacer(Modifier.weight(1f))
                Box(Modifier.size(48.dp).clip(RoundedCornerShape(13.dp))
                    .clickable(enabled = !busy, role = Role.Button, onClick = onEdit), contentAlignment = Alignment.Center) {
                    MirrorLucideIcon("LPencilLine", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp),
                        description = "Edit automation ${row.trigger}")
                }
                Box(Modifier.size(48.dp).clip(RoundedCornerShape(13.dp))
                    .clickable(enabled = !busy, role = Role.Button, onClick = onDelete), contentAlignment = Alignment.Center) {
                    if (deletePending) {
                        Box(Modifier.semantics { contentDescription = "Deleting automation ${row.trigger}" }) {
                            InfoSpinner(BotanicalChrome.muted, Modifier.size(15.dp))
                        }
                    } else MirrorLucideIcon("LTrash2", tint = BotanicalChrome.muted, modifier = Modifier.size(18.dp),
                        description = "Delete automation ${row.trigger}")
                }
            }
        }
    }
}

/** "New automation" glass bottom sheet (web AutomationsCreateSheet). */
@Composable
private fun InfoAutomationCreateSheet(
    submit: suspend (String, String) -> Result<Automation>,
    onDismiss: () -> Unit,
    onCreated: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var trigger by remember { mutableStateOf("") }
    var reply by remember { mutableStateOf("") }
    var pending by remember { mutableStateOf(false) }
    var errorText by remember { mutableStateOf("") }

    val trimmedTrigger = trigger.trim()
    val trimmedReply = reply.trim()
    val triggerInvalid = trimmedTrigger.length < 2 || trimmedTrigger.length > 40
    val replyInvalid = trimmedReply.isEmpty() || trimmedReply.length > 500
    val valid = !triggerInvalid && !replyInvalid

    fun send() {
        if (!valid || pending) return
        pending = true
        errorText = ""
        scope.launch {
            try {
                submit(trimmedTrigger, trimmedReply).getOrThrow()
                currentCoroutineContext().ensureActive()
                onCreated()
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) { errorText = error.message ?: "Could not save the automation"
            } finally { pending = false }
        }
    }

    InfoSheetPanel(title = "New automation", onDismiss = onDismiss, canDismiss = !pending) {
        InfoSheetHeader(
            icon = "LBot",
            subtitle = "Fires once per matching message - as a reply from you",
        )
        Spacer(Modifier.height(12.dp))
        InfoFormLabel("Trigger keyword", "${trimmedTrigger.length}/40")
        InfoInputField(
            value = trigger,
            onValueChange = { if (!pending && it.length <= 40) trigger = it },
            placeholder = "e.g. pricing",
            label = "Trigger keyword", enabled = !pending,
            invalid = trigger.isNotEmpty() && triggerInvalid,
            singleLine = true,
        )
        Text(
            if (trigger.isNotEmpty() && triggerInvalid) {
                "Use 2-40 characters."
            } else {
                "Matched as a standalone word - \"pricing\" will not fire on \"pricinggg\"."
            },
            color = if (trigger.isNotEmpty() && triggerInvalid) InfoInk.Rose else MirrorArt.Faint,
            fontSize = 10.sp,
            lineHeight = 14.sp,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 4.dp),
        )
        Spacer(Modifier.height(6.dp))
        InfoFormLabel("Reply", "${trimmedReply.length}/500")
        InfoInputField(
            value = reply,
            onValueChange = { if (!pending && it.length <= 500) reply = it },
            placeholder = "Sent as a normal message when the keyword appears",
            label = "Automation reply", enabled = !pending,
            invalid = reply.isNotEmpty() && replyInvalid,
            singleLine = false,
        )
        Text(
            if (reply.isNotEmpty() && replyInvalid) {
                "Use 1-500 characters."
            } else {
                "The message lands from your account, marked Automation."
            },
            color = if (reply.isNotEmpty() && replyInvalid) InfoInk.Rose else MirrorArt.Faint,
            fontSize = 10.sp,
            lineHeight = 14.sp,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 4.dp),
        )
        if (errorText.isNotEmpty()) {
            Text(
                errorText,
                color = InfoInk.Rose,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 4.dp, vertical = 2.dp),
            )
        }
        Spacer(Modifier.height(10.dp))
        InfoSolidButton(
            label = "Create automation",
            icon = "LZap",
            enabled = valid && !pending,
            pending = pending,
            onClick = ::send,
        )
    }
}

/** Solid amber full-width sheet button (web bg-amber-500 text-white). */
@Composable
private fun InfoSolidButton(
    label: String,
    icon: String,
    enabled: Boolean,
    pending: Boolean,
    onClick: () -> Unit,
) {
    val actionFill = if (enabled) BotanicalChrome.accent else BotanicalChrome.field
    val actionInk = if (enabled) app.pulse.ui.pulseInkOnAccent(actionFill) else BotanicalChrome.muted
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 48.dp)
            .clip(CircleShape)
            .background(actionFill)
            .clickable(enabled = enabled, role = Role.Button, onClick = onClick)
            .padding(horizontal = 16.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
    ) {
        if (pending) {
            InfoSpinner(actionInk, Modifier.size(16.dp))
        } else {
            MirrorLucideIcon(icon, tint = actionInk, modifier = Modifier.size(16.dp))
        }
        Text(label, color = actionInk, fontSize = 14.sp, fontWeight = FontWeight.Bold)
    }
}

/** "Edit trigger" sheet (web AutomationsEditSheet - only the keyword moves). */
@Composable
private fun InfoAutomationEditSheet(
    submit: suspend (String) -> Result<Automation>,
    automation: Automation,
    onDismiss: () -> Unit,
    onSaved: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    var trigger by remember { mutableStateOf(automation.trigger) }
    var pending by remember { mutableStateOf(false) }
    var errorText by remember { mutableStateOf("") }

    val trimmedTrigger = trigger.trim()
    val triggerInvalid = trimmedTrigger.length < 2 || trimmedTrigger.length > 40
    val unchanged = trimmedTrigger == automation.trigger
    val valid = !triggerInvalid && !unchanged

    fun send() {
        if (!valid || pending) return
        pending = true
        errorText = ""
        scope.launch {
            try {
                submit(trimmedTrigger).getOrThrow()
                currentCoroutineContext().ensureActive()
                onSaved()
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) { errorText = error.message ?: "Could not save the automation"
            } finally { pending = false }
        }
    }

    InfoSheetPanel(title = "Edit trigger", onDismiss = onDismiss, canDismiss = !pending) {
        InfoSheetHeader(
            icon = "LPencilLine",
            subtitle = "Only the keyword moves - the reply stays unchanged",
        )
        Spacer(Modifier.height(12.dp))
        // read-only reply context
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(16.dp))
                .background(MirrorArt.White7)
                .border(1.dp, InfoInk.FieldBorder, RoundedCornerShape(16.dp))
                .padding(horizontal = 12.dp, vertical = 8.dp),
        ) {
            Text(
                "REPLY",
                color = MirrorArt.Faint,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                letterSpacing = 1.4.sp,
            )
            Text(
                automation.reply,
                color = MirrorArt.TextSoft,
                fontSize = 12.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(top = 2.dp),
            )
        }
        Spacer(Modifier.height(10.dp))
        InfoFormLabel("Trigger keyword", "${trimmedTrigger.length}/40")
        InfoInputField(
            value = trigger,
            onValueChange = { if (!pending && it.length <= 40) trigger = it },
            placeholder = "e.g. pricing",
            label = "Trigger keyword", enabled = !pending,
            invalid = trigger.isNotEmpty() && triggerInvalid,
            singleLine = true,
        )
        Text(
            if (trigger.isNotEmpty() && triggerInvalid) {
                "Use 2-40 characters."
            } else {
                "Matched as a standalone word - must stay unique in this chat."
            },
            color = if (trigger.isNotEmpty() && triggerInvalid) InfoInk.Rose else MirrorArt.Faint,
            fontSize = 10.sp,
            lineHeight = 14.sp,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 4.dp),
        )
        if (errorText.isNotEmpty()) {
            Text(
                errorText,
                color = InfoInk.Rose,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 4.dp, vertical = 2.dp),
            )
        }
        Spacer(Modifier.height(10.dp))
        InfoSolidButton(
            label = "Save trigger",
            icon = "LCheck",
            enabled = valid && !pending,
            pending = pending,
            onClick = ::send,
        )
    }
}

/**
 * Safety-number glass sheet (DMs, web SafetySheet): 12x5 digit grid,
 * compare caption, real verify / unverify with settle-refetch.
 */
@Composable
private fun InfoSafetySheet(
    repository: PulseRepository,
    peerId: String,
    peerName: String,
    peerColor: String?,
    onDismiss: () -> Unit,
    onMutated: () -> Unit,
) {
    val scope = rememberCoroutineScope()
    val epoch = repository.attachmentSessionKey()
    val currentPeer = androidx.compose.runtime.rememberUpdatedState(peerId)
    var state by remember(repository, peerId, epoch) { mutableStateOf<SafetyState?>(null) }
    var failed by remember(repository, peerId, epoch) { mutableStateOf(false) }
    var pending by remember(repository, peerId, epoch) { mutableStateOf(false) }
    var errorText by remember(repository, peerId, epoch) { mutableStateOf("") }
    fun owns() = epoch != null && repository.attachmentSessionKey() == epoch && currentPeer.value == peerId

    fun refetch() {
        if (!owns() || pending) return
        val owned = repository.boundToCurrentAccount()
        pending = true
        scope.launch {
            try {
                val fresh = owned.safetyState(peerId).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!owns()) return@launch
                check(fresh.peerId == peerId && app.pulse.protocol.SafetyGrid.groups(fresh.safetyNumber).isNotEmpty()) {
                    "The account comparison code is unavailable."
                }
                state = fresh; failed = false; errorText = ""
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (owns()) { state = null; failed = true; errorText = error.message ?: "Could not refresh account comparison" }
            } finally { if (owns()) pending = false }
        }
    }

    LaunchedEffect(repository, peerId, epoch) { refetch() }

    fun act(verify: Boolean) {
        val basis = state ?: return
        if (!owns() || pending || basis.peerId != peerId || basis.verified == verify ||
            app.pulse.protocol.SafetyGrid.groups(basis.safetyNumber).isEmpty()) return
        val owned = repository.boundToCurrentAccount()
        pending = true; errorText = ""
        scope.launch {
            try {
                val fresh = (if (verify) owned.verifyPeer(peerId) else owned.unverifyPeer(peerId)).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!owns()) return@launch
                check(fresh.peerId == peerId && fresh.verified == verify &&
                    app.pulse.protocol.SafetyGrid.groups(fresh.safetyNumber).isNotEmpty()) {
                    "Comparison change was not confirmed. Refresh the account code."
                }
                state = fresh; failed = false; onMutated()
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (owns()) { state = null; failed = true; errorText = error.message ?: "Comparison change was not confirmed" }
            } finally { if (owns()) pending = false }
        }
    }

    val groups = state?.takeIf { it.peerId == peerId }?.let { app.pulse.protocol.SafetyGrid.groups(it.safetyNumber) }.orEmpty()
    InfoSheetPanel(title = "Safety number", onDismiss = onDismiss, canDismiss = !pending) {
        // peer identity row (web sheet header)
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            MirrorAvatar(
                name = peerName,
                color = peerColor,
                isGroup = false,
                groupId = "",
                online = false,
                showPresence = false,
                sizeDp = 40,
                cornerDp = 20,
            )
            Column(Modifier.weight(1f)) {
                Text(peerName, color = MirrorArt.Text, fontSize = 14.sp, fontWeight = FontWeight.Bold)
                Text(
                    "ACCOUNT COMPARISON",
                    color = MirrorArt.Faint,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.4.sp,
                )
            }
        }
        Spacer(Modifier.height(12.dp))

        if (state == null && !failed) {
            Text("Loading account comparison…", color = MirrorArt.Dim, modifier = Modifier.padding(vertical = 12.dp))
        } else if (groups.isNotEmpty()) {
            app.pulse.ui.PulseComparisonGrid(groups, MirrorArt.Text, BotanicalChrome.field)
        }

        Text(
            "Compare this account code with $peerName. It uses public account IDs, not device encryption keys. A match or saved checkmark does not prove end-to-end encryption.",
            color = MirrorArt.Dim,
            fontSize = 11.sp,
            lineHeight = 15.sp,
            textAlign = TextAlign.Center,
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 4.dp, vertical = 10.dp),
        )

        if (errorText.isNotEmpty()) {
            Text(
                errorText,
                color = InfoInk.Rose,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold,
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 4.dp, vertical = 2.dp),
            )
        }
        if (failed && state == null) {
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                InfoRetryPill { refetch() }
            }
        }

        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            if (groups.isNotEmpty() && state?.verified == true) {
                Row(
                    Modifier
                        .align(Alignment.CenterHorizontally)
                        .clip(CircleShape)
                        .background(InfoInk.AmberSoft)
                        .padding(horizontal = 12.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    MirrorLucideIcon("LBadgeCheck", tint = MirrorArt.Accent2, modifier = Modifier.size(14.dp))
                    Text(
                        "Comparison marked",
                        color = MirrorArt.Accent2,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                    )
                    val verifiedAt = state?.verifiedAtIso
                    if (verifiedAt != null) {
                        Text(
                            "· ${infoListStamp(verifiedAt)}",
                            color = MirrorArt.Accent2,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                    }
                }
                Row(
                    Modifier
                        .fillMaxWidth()
                        .heightIn(min = 48.dp)
                        .clip(RoundedCornerShape(14.dp))
                        .background(BotanicalChrome.field)
                        .clickable(enabled = !pending, role = Role.Button) { act(verify = false) }
                        .padding(horizontal = 12.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                ) {
                    if (pending) {
                        InfoSpinner(InfoInk.Rose, Modifier.size(14.dp))
                    }
                    Text(
                        "Unverify",
                        color = InfoInk.Rose,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Bold,
                    )
                }
            } else if (groups.isNotEmpty()) {
                InfoSolidButton(
                    label = "Mark comparison",
                    icon = "LShieldCheck",
                    enabled = !pending,
                    pending = pending,
                    onClick = { act(verify = true) },
                )
            }
        }
    }
}

/**
 * Add-members glass sub-view (web RoomMemberAddPage): the real directory
 * minus current members, live filter, multi-select rows and the floating
 * "Add N members" action bar over the real addGroupMembers API.
 */
@Composable
private fun InfoAddMembersOverlay(
    repository: PulseRepository,
    conversationId: String,
    existingIds: Set<String>,
    directory: List<User>,
    directoryLoading: Boolean,
    directoryFailed: Boolean,
    onClose: () -> Unit,
    onAdded: (Int) -> Unit,
) {
    val scope = rememberCoroutineScope()
    var draft by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf<Set<String>>(emptySet()) }
    var pending by remember { mutableStateOf(false) }
    var errorText by remember { mutableStateOf("") }

    val accent = BotanicalChrome.accent
    val accentInk = app.pulse.ui.pulseInkOnAccent(accent)
    val accentWash = accent.copy(alpha = 0.09f)
    val actionSurface = BotanicalChrome.sheet.copy(alpha = 1f)
    val canAdd = selected.isNotEmpty() && !pending
    val query = draft.trim().lowercase(Locale.getDefault())
    val candidates = remember(directory, existingIds, query) {
        directory
            .filter { it.id !in existingIds }
            .filter { user ->
                query.isEmpty() ||
                    user.name.lowercase(Locale.getDefault()).contains(query) ||
                    user.handle.lowercase(Locale.getDefault()).contains(query)
            }
    }

    fun submit() {
        if (selected.isEmpty() || pending) return
        val signed = repository.boundReviewedGroupMembers() ?: return
        val origin = signed.attachmentSessionKey() ?: return
        val targets = selected.toList()
        pending = true
        errorText = ""
        scope.launch {
            val res = withContext(Dispatchers.IO) { signed.addGroupMembers(conversationId, targets) }
            pending = false
            if (signed.attachmentSessionKey() != origin || repository.attachmentSessionKey() != origin) return@launch
            res.onSuccess { added ->
                onAdded(added.size)
            }.onFailure {
                errorText = it.message ?: "Could not add members"
            }
        }
    }

    androidx.activity.compose.BackHandler { if (!pending) onClose() }
    Box(
        Modifier
            .fillMaxSize()
            .background(actionSurface)
            .semantics { paneTitle = "Add members" }
            .statusBarsPadding().imePadding(),
    ) {
        Column(Modifier.fillMaxSize()) {
            // header: back + title + selection count
            Row(
                Modifier
                    .fillMaxWidth()
                    .heightIn(min = 56.dp)
                    .padding(horizontal = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                val backInteraction = remember { MutableInteractionSource() }
                val backPressed by backInteraction.collectIsPressedAsState()
                Box(
                    Modifier
                        .size(48.dp)
                        .clip(RoundedCornerShape(14.dp))
                        .background(if (backPressed) BotanicalChrome.field else BotanicalChrome.panel)
                        .border(1.dp, BotanicalChrome.border, CircleShape)
                        .clickable(interactionSource = backInteraction, indication = null, enabled = !pending, role = Role.Button, onClick = onClose),
                    contentAlignment = Alignment.Center,
                ) {
                    MirrorLucideIcon("LChevronLeft", tint = BotanicalChrome.text, modifier = Modifier.size(20.dp), description = "Close add members")
                }
                Column(Modifier.weight(1f)) {
                    Text("Add members", color = BotanicalChrome.text, fontSize = 18.sp, lineHeight = 23.sp,
                        fontWeight = FontWeight.SemiBold, modifier = Modifier.semantics { heading() })
                    Text("People already on this Pulse", color = BotanicalChrome.muted, fontSize = 11.sp)
                }
                Box(
                    Modifier
                        .clip(CircleShape)
                        .background(if (selected.isNotEmpty()) accent.copy(alpha = 0.16f) else BotanicalChrome.field)
                        .padding(horizontal = 10.dp, vertical = 5.dp),
                ) {
                    Text(
                        "${selected.size} selected",
                        color = if (selected.isNotEmpty()) accent else BotanicalChrome.muted,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                    )
                }
            }

            // search
            Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp)) {
                Box(Modifier.weight(1f)) {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .heightIn(min = 40.dp)
                            .clip(CircleShape)
                            .background(BotanicalChrome.field)
                            .border(1.dp, BotanicalChrome.border, CircleShape)
                            .padding(horizontal = 14.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        MirrorLucideIcon("LSearch", tint = BotanicalChrome.muted, modifier = Modifier.size(16.dp))
                        Box(Modifier.weight(1f)) {
                            if (draft.isEmpty()) {
                                Text("Search people", color = BotanicalChrome.muted, fontSize = 14.sp)
                            }
                            BasicTextField(
                                value = draft,
                                onValueChange = { if (it.length <= 40) draft = it },
                                singleLine = true,
                                textStyle = TextStyle(color = BotanicalChrome.text, fontSize = 14.sp),
                                cursorBrush = SolidColor(accent),
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                        if (draft.isNotEmpty()) {
                            Box(
                                Modifier
                                    .size(28.dp)
                                    .clip(CircleShape)
                                    .clickable(onClick = { draft = "" }),
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon("LX", tint = BotanicalChrome.muted, modifier = Modifier.size(14.dp))
                            }
                        }
                    }
                }
            }

            // directory
            Column(
                Modifier
                    .weight(1f)
                    .verticalScroll(rememberScrollState())
                    .padding(start = 12.dp, end = 12.dp, bottom = 116.dp),
            ) {
                when {
                    directoryLoading -> {
                        InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                            Column(Modifier.fillMaxWidth().padding(6.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                InfoPendingNotice("Loading people you can add…")
                            }
                        }
                    }
                    directoryFailed -> {
                        Column(
                            Modifier
                                .fillMaxWidth()
                                .padding(vertical = 48.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Box(
                                Modifier
                                    .size(56.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .background(BotanicalChrome.field),
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon("LUsersRound", tint = BotanicalChrome.muted, modifier = Modifier.size(24.dp))
                            }
                            Text(
                                "Could not load the directory",
                                color = BotanicalChrome.text,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                            Text("Check your connection.", color = BotanicalChrome.muted, fontSize = 12.sp)
                        }
                    }
                    candidates.isEmpty() -> {
                        Column(
                            Modifier
                                .fillMaxWidth()
                                .padding(vertical = 48.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.spacedBy(8.dp),
                        ) {
                            Box(
                                Modifier
                                    .size(56.dp)
                                    .clip(RoundedCornerShape(16.dp))
                                    .background(accentWash),
                                contentAlignment = Alignment.Center,
                            ) {
                                MirrorLucideIcon(
                                    if (query.isNotEmpty()) "LSearchX" else "LUsersRound",
                                    tint = accent,
                                    modifier = Modifier.size(24.dp),
                                )
                            }
                            Text(
                                if (query.isNotEmpty()) "No people match \u201C$query\u201D" else "Everyone is already here",
                                color = BotanicalChrome.text,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                            Text(
                                if (query.isNotEmpty()) "Try a different name or @handle." else "Every account on this Pulse is already in this group.",
                                color = BotanicalChrome.muted,
                                fontSize = 12.sp,
                                lineHeight = 16.sp,
                            )
                        }
                    }
                    else -> {
                        InfoGlassCard(Modifier.fillMaxWidth().padding(6.dp)) {
                            Column(Modifier.fillMaxWidth().padding(6.dp)) {
                                for (user in candidates) {
                                    val isSelected = user.id in selected
                                    val interaction = remember(user.id) { MutableInteractionSource() }
                                    val pressed by interaction.collectIsPressedAsState()
                                    Row(
                                        Modifier
                                            .fillMaxWidth()
                                            .clip(RoundedCornerShape(16.dp))
                                            .background(
                                                when {
                                                    isSelected -> accentWash
                                                    pressed -> InfoInk.Press
                                                    else -> Color.Transparent
                                                },
                                            )
                                            .toggleable(
                                                value = isSelected,
                                                interactionSource = interaction,
                                                indication = null,
                                                enabled = !pending,
                                                role = androidx.compose.ui.semantics.Role.Checkbox,
                                            ) { checked ->
                                                selected = if (checked) selected + user.id else selected - user.id
                                            }
                                            .padding(horizontal = 8.dp, vertical = 8.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                                    ) {
                                        MirrorAvatar(
                                            name = user.name,
                                            color = user.color,
                                            isGroup = false,
                                            groupId = "",
                                            online = false,
                                            showPresence = false,
                                            sizeDp = 40,
                                            cornerDp = 20,
                                        )
                                        Column(Modifier.weight(1f)) {
                                            Text(
                                                user.name,
                                                color = BotanicalChrome.text,
                                                fontSize = 14.sp,
                                                fontWeight = FontWeight.SemiBold,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                            Text(
                                                if (user.handle.isNotBlank()) "@${user.handle}" else (user.bio?.takeIf { it.isNotBlank() } ?: "Member"),
                                                color = BotanicalChrome.muted,
                                                fontSize = 11.sp,
                                                maxLines = 1,
                                                overflow = TextOverflow.Ellipsis,
                                            )
                                        }
                                        Box(
                                            Modifier
                                                .size(28.dp)
                                                .clip(CircleShape)
                                                .background(if (isSelected) accent else Color.Transparent)
                                                .border(
                                                    1.dp,
                                                    if (isSelected) accent else BotanicalChrome.border,
                                                    CircleShape,
                                                ),
                                            contentAlignment = Alignment.Center,
                                        ) {
                                            if (isSelected) {
                                                MirrorLucideIcon(
                                                    "LCheck",
                                                    tint = accentInk,
                                                    modifier = Modifier.size(16.dp),
                                                    strokeWidth = 3f,
                                                )
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        // floating action bar over a scrim gradient
        Column(
            Modifier
                .align(Alignment.BottomCenter)
                .fillMaxWidth()
                .background(
                    Brush.verticalGradient(
                        listOf(actionSurface.copy(alpha = 0f), actionSurface.copy(alpha = 0.78f), actionSurface),
                    ),
                )
                .navigationBarsPadding()
                .padding(horizontal = 16.dp, vertical = 14.dp),
        ) {
            if (errorText.isNotEmpty()) {
                Text(
                    errorText,
                    color = InfoInk.Rose,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.SemiBold,
                    modifier = Modifier.padding(bottom = 6.dp),
                )
            }
            Row(
                Modifier
                    .fillMaxWidth()
                    .heightIn(min = 48.dp)
                    .clip(CircleShape)
                    .background(if (canAdd) accent else BotanicalChrome.field)
                    .border(
                        1.dp,
                        if (canAdd) Color.Transparent else BotanicalChrome.border,
                        CircleShape,
                    )
                    .clickable(enabled = canAdd, onClick = ::submit)
                    .padding(horizontal = 20.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally),
            ) {
                if (pending) {
                    InfoSpinner(BotanicalChrome.muted, Modifier.size(16.dp))
                } else {
                    MirrorLucideIcon(
                        "LUserRoundPlus",
                        tint = if (canAdd) accentInk else BotanicalChrome.muted,
                        modifier = Modifier.size(16.dp),
                    )
                }
                Text(
                    when {
                        pending -> "Adding\u2026"
                        selected.isEmpty() -> "Select people to add"
                        selected.size == 1 -> "Add 1 member"
                        else -> "Add ${selected.size} members"
                    },
                    color = if (canAdd) accentInk else BotanicalChrome.muted,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}

/** Profile and membership actions are siblings, so TalkBack and touch never
 * route a role change through the separately focusable profile control. */
@Composable
@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
private fun InfoMemberRow(
    member: ConversationMember,
    isMe: Boolean,
    online: Boolean,
    isAdminViewer: Boolean,
    adminCount: Int,
    dirUser: User?,
    rolePending: Boolean,
    rolePendingHere: Boolean,
    demoteArmed: Boolean,
    removeArmed: Boolean,
    onOpenUser: () -> Unit,
    onPromote: () -> Unit,
    onDemote: () -> Unit,
    onRemove: () -> Unit,
) {
    val profileInteraction = remember(member.id) { MutableInteractionSource() }
    val focused by profileInteraction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(14.dp)
    val isAdmin = member.role == "admin"
    Column(Modifier.fillMaxWidth().padding(horizontal = 5.dp, vertical = 3.dp)) {
        Row(Modifier.fillMaxWidth().heightIn(min = 54.dp).clip(shape)
            .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
            .clickable(interactionSource = profileInteraction, indication = null, role = Role.Button,
                onClickLabel = "Open member profile", onClick = onOpenUser)
            .padding(horizontal = 8.dp, vertical = 6.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(11.dp)) {
            MirrorAvatar(name = member.name, color = member.color, isGroup = false, groupId = "", online = online,
                showPresence = true, sizeDp = 40, cornerDp = 20)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(if (isMe) "${member.name} (you)" else member.name, color = BotanicalChrome.text,
                    fontSize = 15.sp, lineHeight = 19.sp, fontWeight = FontWeight.SemiBold,
                    maxLines = 2, overflow = TextOverflow.Ellipsis)
                val handle = dirUser?.handle?.takeIf { it.isNotBlank() }
                val subtitle = handle?.let { "@$it" } ?: dirUser?.bio?.takeIf { it.isNotBlank() }
                val role = if (isAdmin) "Admin" else "Member"
                Text(if (subtitle == null) role else "$role · $subtitle", color = BotanicalChrome.muted,
                    fontSize = 12.sp, lineHeight = 16.sp, maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
        }
        if (isAdminViewer && !isMe && (!isAdmin || adminCount > 1)) {
            androidx.compose.foundation.layout.FlowRow(
                Modifier.fillMaxWidth().padding(start = 8.dp, end = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                verticalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                if (!isAdmin) {
                    InfoMemberAction("LCrown", "Make admin", "Make ${member.name} an admin",
                        enabled = !rolePending, onClick = onPromote)
                    InfoMemberAction("LUserRoundMinus", if (removeArmed) "Confirm removal" else "Remove",
                        if (removeArmed) "Confirm removing ${member.name}" else "Review removing ${member.name}",
                        enabled = !rolePending, destructive = removeArmed, onClick = onRemove)
                } else {
                    InfoMemberAction("LUsersRound", if (demoteArmed) "Confirm demotion" else "Demote",
                        if (demoteArmed) "Confirm demoting ${member.name}" else "Review demoting ${member.name}",
                        enabled = !rolePending, destructive = demoteArmed, onClick = onDemote)
                }
            }
            if (rolePendingHere) Text("Updating membership…", color = BotanicalChrome.muted, fontSize = 12.sp,
                modifier = Modifier.padding(start = 8.dp, top = 4.dp).semantics { liveRegion = LiveRegionMode.Polite })
        }
    }
}

@Composable
private fun InfoMemberAction(
    icon: String, label: String, spokenLabel: String,
    enabled: Boolean, destructive: Boolean = false, onClick: () -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(13.dp)
    val ink = if (!enabled) BotanicalChrome.muted else if (destructive) Color(0xFFF9B3AE) else BotanicalChrome.text
    Row(Modifier.heightIn(min = 48.dp).clip(shape)
        .background(if (destructive) InfoInk.Rose15 else BotanicalChrome.field)
        .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
        .clickable(interactionSource = interaction, indication = null, enabled = enabled, role = Role.Button, onClick = onClick)
        .semantics { contentDescription = spokenLabel }.padding(horizontal = 10.dp, vertical = 5.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        MirrorLucideIcon(icon, tint = ink, modifier = Modifier.size(17.dp))
        Text(label, color = ink, fontSize = 13.sp, lineHeight = 16.sp, modifier = Modifier.clearAndSetSemantics {})
    }
}

/** The whole row is the one logical and touch target. The visual thumb
 * never creates a second unlabeled accessibility focus stop. */
@Composable
private fun InfoToggleRow(
    icon: String,
    title: String,
    description: String,
    checked: Boolean,
    enabled: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val focused by interaction.collectIsFocusedAsState()
    val shape = RoundedCornerShape(13.dp)
    Row(Modifier.fillMaxWidth().padding(horizontal = 3.dp).heightIn(min = 52.dp).clip(shape)
        .then(if (focused) Modifier.border(1.dp, BotanicalChrome.accent, shape) else Modifier)
        .toggleable(checked, interactionSource = interaction, indication = null, enabled = enabled,
            role = Role.Switch, onValueChange = onCheckedChange)
        .padding(horizontal = 10.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
        MirrorLucideIcon(icon, tint = if (checked) BotanicalChrome.accent else BotanicalChrome.muted, modifier = Modifier.size(19.dp))
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text(title, color = BotanicalChrome.text, fontSize = 15.sp, lineHeight = 19.sp, fontWeight = FontWeight.Medium)
            Text(description, color = BotanicalChrome.muted, fontSize = 12.sp, lineHeight = 16.sp)
        }
        Switch(checked = checked, onCheckedChange = null, enabled = enabled,
            colors = infoSwitchColors(), modifier = Modifier.clearAndSetSemantics {})
    }
}

@Composable
private fun infoSwitchColors() = SwitchDefaults.colors(
    checkedThumbColor = BotanicalChrome.selectedInk,
    checkedTrackColor = BotanicalChrome.accent,
    uncheckedThumbColor = BotanicalChrome.muted,
    uncheckedTrackColor = BotanicalChrome.field,
    uncheckedBorderColor = BotanicalChrome.border,
)

@Composable
private fun InfoSwitch(
    checked: Boolean,
    label: String,
    onCheckedChange: (Boolean) -> Unit,
    enabled: Boolean = true,
) {
    Switch(
        checked = checked, onCheckedChange = onCheckedChange, enabled = enabled,
        colors = infoSwitchColors(), modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = label },
    )
}
