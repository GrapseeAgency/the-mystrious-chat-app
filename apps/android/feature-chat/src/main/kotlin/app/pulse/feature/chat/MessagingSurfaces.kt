package app.pulse.feature.chat

import kotlinx.coroutines.launch
import app.pulse.ui.media.ChatLocationPrivacy
import app.pulse.ui.media.ChatLocationRequest
import app.pulse.ui.media.rememberChatLocationRequest
import app.pulse.ui.PulseIcons
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.net.Uri
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.pulse.core.time.PulseTime
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.LocationPayload
import app.pulse.domain.model.Message
import app.pulse.domain.model.QuickPhrase
import app.pulse.domain.model.ScheduledItem
import app.pulse.protocol.PulseJson
import app.pulse.protocol.PulseWave7Logic
import app.pulse.protocol.reactionId
import app.pulse.protocol.stampId
import app.pulse.ui.PulseAvatar
import app.pulse.ui.EmberPalette
import app.pulse.ui.PulsePalette
import app.pulse.ui.pulseReactionGlyph
import app.pulse.ui.pulseReactionLabel
import app.pulse.ui.pulseStampGlyph
import app.pulse.ui.pulseStampLabel
import org.json.JSONArray
import org.json.JSONObject

/**
 * R1-W2A - messaging-flow surfaces (web parity, native sheets). The Android
 * sibling of iOS MessagingSurfaces.swift:
 *  · WhoReactedSheet    - F-MS-08/D27 per-member reaction list + toggle
 *  · StickerPickerSheet - F-MS-24/D10 the web's 5 stamp packs (R19-a)
 *  · StickerBubble      - F-MS-24 large stamp render (gradient glyph tile)
 *  · SlashPalette       - F-MS-22/D43 '/'-triggered command palette
 *  · QuickPhrasesRail   - F-MS-29 composer-adjacent quick-phrase chips
 * R19-a: the old 24-emoji reaction grid and emoji sticker packs are gone -
 * reactions and stickers both carry stable ids now and render hand-drawn
 * glyphs (PulseIcons) over the pack gradients.
 */

/**
 * F-MS-08/D27 - who-reacted drawer: per-member list for ONE reaction group
 * (the id is normalized, so legacy stored values merge into the same list) +
 * the same toggle action (web reactionInfo drawer parity).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun WhoReactedSheet(
    message: Message,
    conversation: Conversation?,
    emoji: String,
    viewerId: String?,
    onDismiss: () -> Unit,
    onToggle: (String) -> Unit,
) {
    // The sheet is addressed by the NORMALIZED id: legacy stored values group
    // into the same list and the toggle sends the id back to the VM.
    val reactionGroup = reactionId(emoji)
    val userIds = message.reactions.filter { reactionId(it.emoji) == reactionGroup }.map { it.userId }.distinct()
    val iReacted = viewerId != null && viewerId in userIds
    val memberOf = { id: String -> conversation?.members?.firstOrNull { it.id == id } }

    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(bottom = 20.dp)) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 20.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Icon(
                    pulseReactionGlyph(reactionGroup),
                    contentDescription = pulseReactionLabel(reactionGroup),
                    tint = EmberPalette.Amber,
                    modifier = Modifier.size(20.dp),
                )
                Text(
                    "${userIds.size} ${if (userIds.size == 1) "reaction" else "reactions"}",
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                )
            }
            Spacer(Modifier.height(6.dp))
            LazyColumn(Modifier.fillMaxWidth().heightIn(max = 340.dp)) {
                if (userIds.isEmpty()) {
                    item {
                        Text(
                            "No reactions yet",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(horizontal = 20.dp, vertical = 8.dp),
                        )
                    }
                }
                items(userIds, key = { it }) { userId ->
                    val member = memberOf(userId)
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 20.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        PulseAvatar(
                            name = member?.name ?: "Unknown",
                            colorHex = member?.color,
                            size = 34.dp,
                        )
                        Text(
                            member?.name ?: "Unknown",
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = FontWeight.Medium,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f),
                        )
                        if (userId == viewerId) {
                            Text(
                                "(you)",
                                style = MaterialTheme.typography.labelSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                }
            }
            Row(
                Modifier
                    .padding(horizontal = 20.dp, vertical = 8.dp)
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(14.dp))
                    .background(EmberPalette.Deep)
                    .clickable { onToggle(reactionGroup) }
                    .padding(horizontal = 14.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Icon(
                    pulseReactionGlyph(reactionGroup),
                    contentDescription = null,
                    tint = Color.White,
                    modifier = Modifier.size(18.dp),
                )
                Text(
                    if (iReacted) "Remove your reaction" else "React with ${pulseReactionLabel(reactionGroup)}",
                    color = Color.White,
                    fontWeight = FontWeight.SemiBold,
                )
            }
        }
    }
}

// F-MS-24 - stamp packs (web sticker-picker.tsx STAMP_PACKS 1:1, R19-a):
// five packs of stable stamp ids, each tile rendered as a large hand-drawn
// glyph on the pack gradient. The sent payload stays {emoji: <stamp id>,
// pack: <pack name>} - the payload KEY keeps its historical name, the VALUE
// is now the registry id.

internal data class StampPack(
    val name: String,
    val badge: ImageVector,
    /** Tile gradient (web tailwind from-X to-Y pairs). */
    val gradientFrom: Color,
    val gradientTo: Color,
    val items: List<String>,
)

internal val STAMP_PACKS: List<StampPack> = listOf(
    StampPack(
        "Signal", PulseIcons.Bolt,
        Color(0xFFFFB86B), Color(0xFFFF7A3D), // EMB-B: ember amber -> deep ember
        listOf("bolt", "flame", "sparkles", "rocket", "target", "star"),
    ),
    StampPack(
        "Celebrate", PulseIcons.Heart,
        Color(0xFFFB7185), Color(0xFFEC4899), // rose-400 -> pink-500
        listOf("trophy", "crown", "gift", "cake", "music", "heart"),
    ),
    StampPack(
        "Create", PulseIcons.Smile,
        Color(0xFFFBBF24), Color(0xFFF97316), // amber-400 -> orange-500
        listOf("palette", "camera", "mic", "gamepad", "brain", "drama"),
    ),
    StampPack(
        "Nature", PulseIcons.Paw,
        Color(0xFFA3E635), Color(0xFF22C55E), // lime-400 -> green-500
        listOf("leaf", "moon", "drop", "planet", "coffee", "paw"),
    ),
    StampPack(
        "Marks", PulseIcons.Thumb,
        Color(0xFFA78BFA), Color(0xFFD946EF), // violet-400 -> fuchsia-500
        listOf("smile", "pin", "sun", "shield", "key", "thumbsup", "thumbsdown"),
    ),
)

/** Gradient for a stamp's pack (unknown packs fall back to the Signal pair). */
internal fun stampGradient(pack: String): List<Color> =
    STAMP_PACKS.firstOrNull { it.name == pack }
        ?.let { listOf(it.gradientFrom, it.gradientTo) }
        ?: listOf(STAMP_PACKS[0].gradientFrom, STAMP_PACKS[0].gradientTo)

/** Parse a sticker payload blob - null when absent/garbled (web parseSticker). */
internal fun stickerOf(message: Message): Pair<String, String>? {
    val payload = PulseWave7Logic.stickerPayload(message.payload) ?: return null
    return payload.emoji to payload.pack
}

/**
 * Local recents for the sticker picker - SharedPreferences mirror of the web
 * localStorage "pulse.sticker-recents.v1" (max 12). Sent data stays real chat
 * data; recents are a local nicety only.
 */
object StickerRecents {
    private const val KEY = "pulse.sticker-recents.v1"
    private const val MAX = 12
    private const val FILE = "pulse_sticker_prefs"

    private fun prefs(context: Context): SharedPreferences =
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE)

    fun load(context: Context): List<Pair<String, String>> = runCatching {
        val raw = prefs(context).getString(KEY, null) ?: return emptyList()
        val array = JSONArray(raw)
        (0 until array.length())
            .map { array.getJSONObject(it) }
            .mapNotNull { obj ->
                // Normalize legacy emoji recents through the stamp registry so
                // pre-id entries render the same designed glyph everywhere.
                val stamp = stampId(obj.optString("emoji"))
                val pack = obj.optString("pack", "Signal")
                stamp to pack
            }
            .take(MAX)
    }.getOrDefault(emptyList())

    fun remember(context: Context, emoji: String, pack: String) {
        runCatching {
            val next = listOf(emoji to pack) + load(context).filterNot { it.first == emoji && it.second == pack }
            val array = JSONArray()
            next.take(MAX).forEach { (e, p) ->
                array.put(JSONObject().put("emoji", e).put("pack", p))
            }
            prefs(context).edit().putString(KEY, array.toString()).apply()
        }
    }
}

/** F-MS-24 - the sticker packs sheet: recents strip + pack tabs + 3-col grid. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun StickerPickerSheet(
    onDismiss: () -> Unit,
    onPick: (emoji: String, pack: String) -> Unit,
) {
    val context = LocalContext.current
    var packIndex by remember { mutableIntStateOf(0) }
    val recents = remember { StickerRecents.load(context) }
    val active = STAMP_PACKS[packIndex.coerceIn(0, STAMP_PACKS.lastIndex)]

    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = rememberModalBottomSheetState(),
        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        contentColor = MaterialTheme.colorScheme.onSurface,
    ) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp).padding(bottom = 18.dp)) {
            if (recents.isNotEmpty()) {
                Text(
                    "RECENT",
                    style = MaterialTheme.typography.labelSmall,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(start = 6.dp, bottom = 4.dp),
                )
                Row(
                    Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(bottom = 8.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    recents.forEach { (stamp, pack) ->
                        StampTile(stamp = stamp, pack = pack, size = 44.dp, glyphSize = 20.dp) {
                            StickerRecents.remember(context, stamp, pack)
                            onPick(stamp, pack)
                        }
                    }
                }
            }
            Row(
                Modifier.fillMaxWidth().selectableGroup(),
                horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                STAMP_PACKS.forEachIndexed { index, pack ->
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = if (index == packIndex) {
                            MaterialTheme.colorScheme.primaryContainer
                        } else {
                            MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f)
                        },
                        modifier = Modifier
                            .weight(1f)
                            .selectable(selected = index == packIndex, role = Role.Tab) { packIndex = index }
                            .semantics { contentDescription = "${pack.name} pack" },
                    ) {
                        Box(contentAlignment = Alignment.Center, modifier = Modifier.padding(vertical = 6.dp)) {
                            Icon(
                                pack.badge,
                                contentDescription = null,
                                tint = if (index == packIndex) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = Modifier.size(17.dp),
                            )
                        }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            LazyVerticalGrid(
                columns = GridCells.Fixed(3),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                modifier = Modifier
                    .fillMaxWidth()
                    .heightIn(max = 300.dp),
            ) {
                items(active.items) { stamp ->
                    StampTile(stamp = stamp, pack = active.name, size = 84.dp, glyphSize = 40.dp) {
                        StickerRecents.remember(context, stamp, active.name)
                        onPick(stamp, active.name)
                    }
                }
            }
            Spacer(Modifier.height(4.dp))
            Text(
                "${active.name} pack · tap to send - stays open for combos",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.fillMaxWidth(),
                textAlign = TextAlign.Center,
            )
        }
    }
}

/**
 * A stamp tile: the pack gradient card with the stamp's hand-drawn glyph in
 * white (web StampTile gradient classes + designed glyph, R19-a). The tile
 * sends the stamp ID - the raw registry value is never displayed.
 */
@Composable
private fun StampTile(
    stamp: String,
    pack: String,
    size: Dp,
    glyphSize: Dp,
    onPick: () -> Unit,
) {
    Box(
        modifier = Modifier
            .size(size)
            .clip(RoundedCornerShape((size.value * 0.28f).dp))
            .background(Brush.linearGradient(stampGradient(pack)))
            .clickable(onClick = onPick)
            .semantics {
                contentDescription = "Send the ${pulseStampLabel(stamp)} stamp from $pack"
            },
        contentAlignment = Alignment.Center,
    ) {
        Icon(
            pulseStampGlyph(stamp),
            contentDescription = null,
            tint = Color.White,
            modifier = Modifier.size(glyphSize),
        )
    }
}

/**
 * F-MS-24 - sticker rows render as a LARGE stamp tile with no bubble chrome.
 * The payload value normalizes through the stamp registry, so legacy pre-id
 * sticker messages render the same designed glyph as new ones.
 */
@Composable
internal fun StickerBubble(
    message: Message,
    modifier: Modifier = Modifier,
) {
    val sticker = stickerOf(message)
    val stamp = sticker?.first.orEmpty()
    Box(modifier = modifier.padding(2.dp)) {
        Box(
            modifier = Modifier
                .size(76.dp)
                .clip(RoundedCornerShape(21.dp))
                .background(Brush.linearGradient(stampGradient(sticker?.second.orEmpty())))
                .semantics {
                    contentDescription = "Sticker" + (sticker?.second?.let { " from $it" } ?: "")
                },
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                pulseStampGlyph(stamp),
                contentDescription = pulseStampLabel(stamp),
                tint = Color.White,
                modifier = Modifier.size(44.dp),
            )
        }
    }
}

// ── F-MS-22/D43 - '/'-triggered command palette (web slash-palette port) ──

/**
 * Palette rows above the composer whenever the draft starts with '/'. Same
 * 25-command set + fuzzy subsequence filter as the web slash-palette.tsx,
 * capped at 6 candidates.
 */
@Composable
internal fun SlashPalette(
    draft: String,
    onPick: (PulseSlash.SlashCommand) -> Unit,
) {
    val matches = remember(draft) { PulseSlash.paletteMatches(draft) }
    if (matches.isEmpty()) return
    Surface(
        color = MaterialTheme.colorScheme.surface,
        tonalElevation = 3.dp,
        shape = RoundedCornerShape(14.dp),
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 12.dp, vertical = 4.dp),
    ) {
        Column(Modifier.padding(vertical = 4.dp)) {
            matches.forEach { command ->
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clickable { onPick(command) }
                        .padding(horizontal = 14.dp, vertical = 9.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        command.cmd,
                        fontFamily = FontFamily.Monospace,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Bold,
                        color = PulsePalette.Emerald,
                    )
                    if (command.args.isNotEmpty()) {
                        Spacer(Modifier.width(6.dp))
                        Text(
                            command.args,
                            fontFamily = FontFamily.Monospace,
                            fontSize = 11.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Spacer(Modifier.weight(1f))
                    Text(
                        command.help,
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.width(120.dp),
                    )
                }
            }
        }
    }
}

// ── F-MS-18 - /schedule arms a delayed send (server window 30 s…30 d) ──────

/**
 * Compact delayed-send armer for the /slash palette - the three web schedule
 * presets (iOS ScheduleSheet parity). The server enforces the 30 s minimum
 * and 30-day horizon; presets land safely inside it.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun ScheduleSheet(
    draft: String,
    busy: Boolean,
    onDismiss: () -> Unit,
    onSchedule: (iso: String) -> Unit,
) {
    val presets = remember {
        listOf(
            "In 1 hour" to 3_600_000L,
            "Tomorrow 9:00" to -1L,
            "In 1 week" to 7 * 86_400_000L,
        )
    }
    val times = remember {
        val now = java.time.Instant.now()
        val zone = java.time.ZoneId.systemDefault()
        listOf(app.pulse.domain.sync.ScheduleTimes.Preset.HOUR, app.pulse.domain.sync.ScheduleTimes.Preset.TOMORROW_MORNING,
            app.pulse.domain.sync.ScheduleTimes.Preset.WEEK).map { app.pulse.domain.sync.ScheduleTimes.resolve(it, now, zone) }
    }
    var selected by remember { mutableIntStateOf(0) }
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).padding(bottom = 24.dp)) {
            Text("Schedule message", fontSize = 17.sp, fontWeight = FontWeight.Bold)
            Text(
                draft.ifBlank { "(empty message)" },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.padding(top = 2.dp),
            )
            Spacer(Modifier.height(10.dp))
            Column(Modifier.selectableGroup(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                presets.forEachIndexed { index, (label, _) ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(12.dp))
                            .background(if (selected == index) MaterialTheme.colorScheme.primaryContainer else Color.Transparent)
                            .selectable(selected = selected == index, enabled = !busy, role = Role.RadioButton) { selected = index }
                            .padding(horizontal = 8.dp, vertical = 10.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            label,
                            style = MaterialTheme.typography.bodyMedium,
                            color = if (selected == index) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurface,
                            modifier = Modifier.weight(1f),
                        )
                        if (selected == index) {
                            Icon(
                                PulseIcons.Check,
                                contentDescription = null,
                                tint = MaterialTheme.colorScheme.onPrimaryContainer,
                                modifier = Modifier.size(18.dp),
                            )
                        }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Button(
                onClick = {
                    val iso = times[selected].toString()
                    onSchedule(iso)
                },
                enabled = !busy,
                modifier = Modifier.fillMaxWidth(),
            ) { Text("Schedule") }
        }
    }
}

// ── R3-B item 3 - scheduled sends manager (web ScheduledListDrawer) ───────

/**
 * The web chat-room.tsx:8661-8755 drawer, ported: the viewer's pending
 * delayed sends for THIS room with per-row cancel (DELETE /api/scheduled/{id}
 * via the VM's existing cancelScheduled), refused rows kept visible ("Not
 * sent - blocked · was {stamp}"), honest loading and the verbatim empty
 * state. Consumes the ChatRoomViewModel `scheduled` StateFlow.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun ScheduledSendsSheet(
    items: List<ScheduledItem>,
    loading: Boolean,
    error: String?,
    busy: Boolean,
    onRetry: () -> Unit,
    onCancel: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp).padding(bottom = 24.dp)) {
            Row(
                Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.Center,
            ) {
                Icon(
                    PulseIcons.Clock,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(15.dp),
                )
                Spacer(Modifier.width(6.dp))
                Text(
                    if (loading) { "Loading scheduled messages" } else if (error != null) { "Scheduled messages unavailable" } else if (items.isEmpty()) {
                        "Nothing scheduled"
                    } else {
                        "${items.size} scheduled ${if (items.size == 1) "message" else "messages"}"
                    },
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold,
                )
            }
            error?.let { TextButton(onClick = onRetry, enabled = !busy) { Text("$it · Retry") } }
            when {
                loading -> Row(
                    Modifier.fillMaxWidth().padding(vertical = 20.dp),
                    horizontalArrangement = Arrangement.Center,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    CircularProgressIndicator(modifier = Modifier.size(15.dp), strokeWidth = 2.dp)
                    Spacer(Modifier.width(8.dp))
                    Text(
                        "Loading scheduled messages",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.semantics { contentDescription = "Loading scheduled messages" },
                    )
                }
                items.isEmpty() && error != null -> Unit
                items.isEmpty() -> Text(
                    "Draft a message and choose \u201CSchedule message\u201D - it sends itself later.",
                    fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 22.dp),
                )
                else -> LazyColumn(
                    Modifier
                        .heightIn(max = 320.dp)
                        .padding(vertical = 6.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(items, key = { it.id }) { item ->
                        val refused = item.cancelledAtIso != null
                        Column(
                            Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(16.dp))
                                .background(
                                    if (refused) {
                                        MaterialTheme.colorScheme.error.copy(alpha = 0.08f)
                                    } else {
                                        MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.45f)
                                    },
                                )
                                .padding(10.dp),
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    if (refused) PulseIcons.Ban else PulseIcons.Clock,
                                    contentDescription = null,
                                    tint = if (refused) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary,
                                    modifier = Modifier.size(14.dp),
                                )
                                Spacer(Modifier.width(6.dp))
                                Text(
                                    if (refused) {
                                        "Not sent - " + when (item.cancelledReason) {
                                            "blocked" -> "blocked"
                                            "not_member" -> "no longer a member"
                                            "announcement_only" -> "only admins can post"
                                            "conversation_missing" -> "chat unavailable"
                                            else -> "dispatch refused"
                                        } + " · was " + PulseTime.listStamp(item.scheduledAtIso)
                                    } else {
                                        PulseTime.listStamp(item.scheduledAtIso) + " · " + PulseTime.clock(item.scheduledAtIso)
                                    },
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold,
                                    letterSpacing = 0.4.sp,
                                    color = if (refused) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary,
                                )
                                Spacer(Modifier.weight(1f))
                                IconButton(
                                    onClick = { onCancel(item.id) },
                                    enabled = !busy,
                                    modifier = Modifier
                                        .size(28.dp)
                                        .semantics {
                                            contentDescription = if (refused) {
                                                "Remove this blocked message"
                                            } else {
                                                "Cancel this scheduled message"
                                            }
                                        },
                                ) {
                                    Icon(
                                        PulseIcons.Trash,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                        modifier = Modifier.size(15.dp),
                                    )
                                }
                            }
                            Text(
                                item.content.replace(Regex("\\s+"), " ").trim(),
                                fontSize = 13.sp,
                                lineHeight = 17.sp,
                                maxLines = 3,
                                overflow = TextOverflow.Ellipsis,
                                color = if (refused) {
                                    MaterialTheme.colorScheme.onSurfaceVariant
                                } else {
                                    MaterialTheme.colorScheme.onSurface
                                },
                                textDecoration = if (refused) TextDecoration.LineThrough else null,
                            )
                        }
                    }
                }
            }
            Spacer(Modifier.height(8.dp))
            Surface(
                shape = RoundedCornerShape(16.dp),
                color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.6f),
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .clickable(onClick = onDismiss),
            ) {
                Text(
                    "Close",
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 13.dp),
                )
            }
        }
    }
}

// ── /help - the full command list (web help sheet parity) ─────────────────

@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun SlashHelpDialog(onDismiss: () -> Unit) {
    // Section 13 item 11 - audited, NOT protected: static command reference,
    // no room content in this AlertDialog's separate window.
    androidx.compose.material3.AlertDialog(
        onDismissRequest = onDismiss,
        confirmButton = { TextButton(onClick = onDismiss) { Text("Got it") } },
        title = { Text("Slash commands") },
        text = {
            LazyColumn(Modifier.heightIn(max = 380.dp)) {
                items(PulseSlash.COMMANDS) { command ->
                    Column(Modifier.padding(vertical = 3.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                command.cmd,
                                fontFamily = FontFamily.Monospace,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = PulsePalette.Emerald,
                            )
                            if (command.args.isNotEmpty()) {
                                Spacer(Modifier.width(6.dp))
                                Text(
                                    command.args,
                                    fontFamily = FontFamily.Monospace,
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                        }
                        Text(
                            command.help,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        },
    )
}

/**
 * Composer-adjacent quick-phrase chips (spec F-MS-29). Tap → the phrase text
 * is inserted into the composer draft; the trailing "+" opens the manage
 * sheet. Rows come from GET /api/users/{id}/phrases (viewer-owned).
 */
@Composable
internal fun QuickPhrasesRail(
    phrases: List<QuickPhrase>,
    onUse: (String) -> Unit,
    onManage: () -> Unit,
) {
    // R6 - M2: zero phrases no longer hides the rail entirely - the web shows
    // a labeled "+ Quick phrase" pill as the manager entry (chat-room.tsx:
    // 5089-5105); without it the manager was unreachable for fresh accounts.
    if (phrases.isEmpty()) {
        Surface(
            shape = RoundedCornerShape(999.dp),
            color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
            modifier = Modifier
                .padding(horizontal = 10.dp, vertical = 4.dp)
                .clip(RoundedCornerShape(999.dp))
                .clickable(onClick = onManage)
                .semantics { contentDescription = "Manage quick phrases" },
        ) {
            Row(
                Modifier.padding(horizontal = 12.dp, vertical = 7.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(5.dp),
            ) {
                Icon(
                    PulseIcons.Plus,
                    contentDescription = null,
                    tint = PulsePalette.Emerald,
                    modifier = Modifier.size(13.dp),
                )
                Text(
                    "Quick phrase",
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        return
    }
    Row(
        Modifier
            .fillMaxWidth()
            .horizontalScroll(rememberScrollState())
            .padding(horizontal = 10.dp, vertical = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        phrases.forEach { phrase ->
            Surface(
                shape = RoundedCornerShape(999.dp),
                color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
                modifier = Modifier
                    .clip(RoundedCornerShape(999.dp))
                    .clickable { onUse(phrase.text) },
            ) {
                Text(
                    phrase.text,
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                    modifier = Modifier
                        .widthIn(max = 200.dp)
                        .padding(horizontal = 12.dp, vertical = 7.dp),
                )
            }
        }
        Surface(
            shape = CircleShape,
            color = PulsePalette.Emerald.copy(alpha = 0.14f),
            modifier = Modifier
                .size(26.dp)
                .clip(CircleShape)
                .clickable(onClick = onManage)
                .semantics { contentDescription = "Manage quick phrases" },
        ) {
            Box(contentAlignment = Alignment.Center) {
                Icon(
                    PulseIcons.Plus,
                    contentDescription = null,
                    tint = PulsePalette.Emerald,
                    modifier = Modifier.size(15.dp),
                )
            }
        }
    }
}

/** F-MS-29 - manage sheet: add (≤120 chars, server caps 12 rows) + delete. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun PhrasesSheet(
    phrases: List<QuickPhrase>,
    busy: Boolean,
    onDismiss: () -> Unit,
    onAdd: (String, () -> Unit) -> Unit,
    onEdit: (QuickPhrase, String, () -> Unit) -> Unit,
    onDelete: (QuickPhrase) -> Unit,
) {
    var text by remember { mutableStateOf("") }
    var editing by remember { mutableStateOf<QuickPhrase?>(null) }
    var deleting by remember { mutableStateOf<QuickPhrase?>(null) }
    var replacement by remember { mutableStateOf("") }
    editing?.let { phrase ->
        androidx.compose.material3.AlertDialog(onDismissRequest = { if (!busy) editing = null },
            title = { Text("Edit phrase") }, text = {
                BasicField(replacement, { if (it.length <= 120) replacement = it }, placeholder = "Phrase",
                    modifier = Modifier.fillMaxWidth())
            }, confirmButton = {
                TextButton(enabled = !busy && replacement.isNotBlank() && replacement.trim() != phrase.text,
                    onClick = { onEdit(phrase, replacement) { editing = null } }) { Text("Save phrase") }
            }, dismissButton = { TextButton(onClick = { editing = null }, enabled = !busy) { Text("Cancel") } })
    }
    deleting?.let { phrase ->
        androidx.compose.material3.AlertDialog(onDismissRequest = { deleting = null }, title = { Text("Delete phrase?") },
            text = { Text(phrase.text) }, confirmButton = {
                TextButton(enabled = !busy, onClick = { deleting = null; onDelete(phrase) }) { Text("Delete") }
            }, dismissButton = { TextButton(onClick = { deleting = null }) { Text("Cancel") } })
    }
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).padding(bottom = 24.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    PulseIcons.Smile,
                    contentDescription = null,
                    tint = PulsePalette.Emerald,
                    modifier = Modifier.size(18.dp),
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    "Quick phrases",
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f),
                )
                Text(
                    "${phrases.size}/12",
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Text(
                "One-tap lines for the composer - synced to your account.",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 2.dp),
            )
            Spacer(Modifier.height(10.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.weight(1f)) {
                    BasicField(
                        value = text,
                        onValueChange = { if (it.length <= 120) text = it },
                        placeholder = "Add a phrase…",
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                Spacer(Modifier.width(8.dp))
                Text(
                    "Add",
                    style = MaterialTheme.typography.labelMedium,
                    fontWeight = FontWeight.SemiBold,
                    color = if (text.isBlank() || busy) {
                        MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.5f)
                    } else {
                        PulsePalette.Emerald
                    },
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .clickable(enabled = text.isNotBlank() && !busy && phrases.size < 12) {
                            val draft = text
                            onAdd(draft.trim()) { if (text == draft) text = "" }
                        }
                        .padding(horizontal = 10.dp, vertical = 6.dp),
                )
            }
            Spacer(Modifier.height(8.dp))
            LazyColumn(Modifier.fillMaxWidth().heightIn(max = 320.dp)) {
                if (phrases.isEmpty()) {
                    item {
                        Text(
                            "No quick phrases yet - add your first one",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(vertical = 8.dp),
                        )
                    }
                }
                items(phrases, key = { it.id }) { phrase ->
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(vertical = 4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(
                            phrase.text,
                            style = MaterialTheme.typography.bodyMedium,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis,
                            modifier = Modifier.weight(1f),
                        )
                        TextButton(enabled = !busy, onClick = { editing = phrase; replacement = phrase.text }) { Text("Edit") }
                        IconButton(
                            onClick = { deleting = phrase },
                            enabled = !busy,
                            modifier = Modifier.size(32.dp),
                        ) {
                            Icon(
                                PulseIcons.Trash,
                                contentDescription = "Delete phrase",
                                tint = PulsePalette.Rose,
                                modifier = Modifier.size(17.dp),
                            )
                        }
                    }
                }
            }
        }
    }
}

// ── R1-W2F - F-MD-07 location share (web location-share.tsx / iOS
//    MessagingSurfaces.swift:485 LocationShareSheet siblings) ──────────────

/** Web location-share.tsx DEFAULT_LABEL. */
internal const val LOCATION_DEFAULT_LABEL = "Current location"

/**
 * Safe-parse a `kind:"location"` payload blob {lat,lng,label} - web
 * parseLocationPayload parity: garbled/missing coordinates fail the decode →
 * null (the row degrades to its body text); a blank label gets the default.
 */
internal fun locationOf(message: Message): LocationPayload? {
    val raw = message.payload ?: return null
    val parsed = runCatching {
        PulseJson.decodeFromString(LocationPayload.serializer(), raw)
    }.getOrNull() ?: return null
    return if (parsed.label.isBlank()) parsed.copy(label = LOCATION_DEFAULT_LABEL) else parsed
}

/** Web coordText - "12.3457° N, 67.8901° W" (locale-safe, tabular digits). */
internal fun coordinateText(lat: Double, lng: Double): String =
    String.format(java.util.Locale.US, "%.4f° %s, %.4f° %s",
        Math.abs(lat), if (lat >= 0) "N" else "S",
        Math.abs(lng), if (lng >= 0) "E" else "W",
    )

/**
 * Location pin row - the tappable render for `kind:"location"` messages.
 * Tap → ACTION_VIEW on a geo:lat,lng URI (the system maps picker; a device
 * without any maps app is caught, never crashes). A garbled payload
 * degrades honestly to the row's body text (web falls back too).
 */
@OptIn(ExperimentalFoundationApi::class)
@Composable
internal fun LocationPinBubble(
    message: Message,
    mine: Boolean,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val pin = locationOf(message)
    if (pin == null) {
        Text(
            message.body.ifBlank { LOCATION_DEFAULT_LABEL },
            color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
            style = MaterialTheme.typography.bodyMedium,
            modifier = modifier,
        )
        return
    }
    val background = if (mine) {
        Brush.verticalGradient(listOf(PulsePalette.Emerald, PulsePalette.EmeraldDeep))
    } else {
        SolidColor(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.85f))
    }
    val accent = if (mine) Color.White else PulsePalette.Emerald
    val sub = if (mine) Color.White.copy(alpha = 0.78f) else MaterialTheme.colorScheme.onSurfaceVariant
    Surface(shape = RoundedCornerShape(14.dp), color = Color.Transparent, modifier = modifier) {
        Row(
            Modifier
                .background(background, RoundedCornerShape(14.dp))
                .combinedClickable(onClick = {
                    runCatching {
                        context.startActivity(
                            Intent(
                                Intent.ACTION_VIEW,
                                Uri.parse(
                                    "geo:${pin.lat},${pin.lng}?q=${pin.lat},${pin.lng}(" +
                                        Uri.encode(pin.label.ifBlank { LOCATION_DEFAULT_LABEL }) + ")",
                                ),
                            ),
                        )
                    }
                })
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                Modifier
                    .size(34.dp)
                    .clip(CircleShape)
                    .background(if (mine) Color.White.copy(alpha = 0.2f) else PulsePalette.Emerald.copy(alpha = 0.16f)),
                contentAlignment = Alignment.Center,
            ) {
                Icon(PulseIcons.MapPin, contentDescription = "Location pin", tint = accent, modifier = Modifier.size(19.dp))
            }
            Spacer(Modifier.width(9.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    pin.label,
                    color = if (mine) Color.White else MaterialTheme.colorScheme.onSurface,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
                Text(
                    String.format(java.util.Locale.US, "%.2f, %.2f", pin.lat, pin.lng),
                    color = sub,
                    fontSize = 10.5.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Spacer(Modifier.width(8.dp))
            Icon(
                PulseIcons.ArrowUpRight,
                contentDescription = "Open in maps",
                tint = accent,
                modifier = Modifier.size(15.dp),
            )
        }
    }
}

/**
 * Location confirm sheet (web LocationShareSheet flow): one-shot fix →
 * coords + label → REAL kind:'location' message. The sheet owns NO
 * transport - onConfirm hands the confirmed pin to the room, which POSTs it.
 * Permission denial is an inline explainer + Settings hand-off (D30/D31
 * house pattern); the runtime gate itself lives at the screen layer.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun LocationShareSheet(
    onOpenSettings: () -> Unit,
    canReview: () -> Boolean,
    destination: String,
    onConfirm: suspend (pin: app.pulse.ui.media.ReviewedLocationPin, label: String, stillPresented: () -> Boolean) -> Boolean,
    onDismiss: () -> Unit,
) {
    val context = LocalContext.current
    val location = rememberChatLocationRequest()
    val allowed by remember(context) { ChatLocationPrivacy.state(context) }.collectAsState()
    var label by remember { mutableStateOf("") }
    val pin = location.pin
    val launch = androidx.compose.runtime.rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    val latestReview by androidx.compose.runtime.rememberUpdatedState(canReview)
    val current = canReview()
    LaunchedEffect(current, allowed) { if (!current || !allowed) location.clear() }
    fun requestPin() { if (latestReview() && !busy) location.request() }
    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = rememberModalBottomSheetState(),
        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        contentColor = MaterialTheme.colorScheme.onSurface,
    ) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).padding(bottom = 26.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    PulseIcons.MapPin,
                    contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.size(18.dp),
                )
                Spacer(Modifier.width(8.dp))
                Text("Share location", fontSize = 17.sp, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.height(12.dp))
            when {
                !current -> Text("The original chat changed. Close this sheet and review a new pin.",
                    style = MaterialTheme.typography.bodySmall)
                !allowed -> Text("Location sharing is off. You can turn it on in Anuxeve Settings → Privacy.",
                    style = MaterialTheme.typography.bodySmall)
                location.status == ChatLocationRequest.Status.IDLE -> {
                    Text("Find an approximate position. Nothing is shared until you confirm.",
                        style = MaterialTheme.typography.bodySmall)
                    TextButton(enabled = !busy, onClick = ::requestPin) { Text("Find approximate location") }
                }
                location.status == ChatLocationRequest.Status.DENIED -> Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.fillMaxWidth()) {
                    Icon(
                        PulseIcons.MapPinSlash,
                        contentDescription = null,
                        tint = PulsePalette.Rose,
                        modifier = Modifier.size(30.dp),
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        "Location access is off - enable it in Settings to share a pin",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        textAlign = TextAlign.Center,
                    )
                    Spacer(Modifier.height(10.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        TextButton(onClick = onOpenSettings) { Text("Open Settings") }
                        TextButton(enabled = !busy, onClick = ::requestPin) {
                            Text("Retry", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
                // No provider / fix refused - retry re-runs the one-shot read.
                location.status == ChatLocationRequest.Status.FAILED -> Column(horizontalAlignment = Alignment.CenterHorizontally, modifier = Modifier.fillMaxWidth()) {
                    Icon(
                        PulseIcons.MapPinSlash,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(30.dp),
                    )
                    Spacer(Modifier.height(8.dp))
                    Text(
                        "Couldn't get a fix - check that location is on, then retry",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        textAlign = TextAlign.Center,
                    )
                    Spacer(Modifier.height(10.dp))
                    TextButton(enabled = !busy, onClick = ::requestPin) {
                        Text("Retry", color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                    }
                }
                pin != null -> {
                    TextButton(enabled = !busy, onClick = ::requestPin) { Text("Refresh location") }
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            PulseIcons.MapPin,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.size(17.dp),
                        )
                        Spacer(Modifier.width(7.dp))
                        Text(
                            String.format(java.util.Locale.US, "%.2f, %.2f", pin.lat, pin.lng),
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                    Spacer(Modifier.height(10.dp))
                    BasicField(
                        value = label,
                        onValueChange = { if (it.length <= 80) label = it },
                        placeholder = LOCATION_DEFAULT_LABEL,
                        modifier = Modifier.fillMaxWidth(),
                    )
                    Spacer(Modifier.height(12.dp))
                    Surface(
                        shape = RoundedCornerShape(12.dp),
                        color = MaterialTheme.colorScheme.primary,
                        contentColor = MaterialTheme.colorScheme.onPrimary,
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(12.dp))
                            .clickable(enabled = !busy && current) {
                                val confirmed = location.confirmedPin(context)
                                if (confirmed == null || !latestReview()) { location.clear(); return@clickable }
                                val reviewedLabel = label.trim().take(80).ifBlank { LOCATION_DEFAULT_LABEL }
                                busy = true
                                launch.launch {
                                    try {
                                        val saved = onConfirm(confirmed, reviewedLabel) {
                                            latestReview() && location.confirmedPin(context) === confirmed
                                        }
                                        if (saved) { location.clear(); onDismiss() }
                                    } finally { busy = false }
                                }
                            },
                    ) {
                        Text(
                            if (busy) "Saving pin…" else "Send location",
                            color = MaterialTheme.colorScheme.onPrimary,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            textAlign = TextAlign.Center,
                            modifier = Modifier.padding(vertical = 12.dp),
                        )
                    }
                    Spacer(Modifier.height(6.dp))
                    Text(
                        "Sends this approximate pin to $destination only.",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                else -> Row(horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                    CircularProgressIndicator(Modifier.size(15.dp), strokeWidth = 2.dp, color = MaterialTheme.colorScheme.primary)
                    Spacer(Modifier.width(10.dp))
                    Text(
                        "Finding your location…",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
    }
}
