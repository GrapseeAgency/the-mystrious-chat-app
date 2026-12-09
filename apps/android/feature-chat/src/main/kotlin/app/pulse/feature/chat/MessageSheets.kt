package app.pulse.feature.chat

import app.pulse.domain.model.allowsDetachedInteractionBody
import app.pulse.domain.model.mayPrepareForward
import app.pulse.domain.sync.interactionPreview

import app.pulse.domain.sync.canUseSavedLibrary

import app.pulse.ui.PulseIcons
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
// R1-W2F - F-MD-06 translation action.
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import kotlinx.coroutines.launch
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import app.pulse.core.time.PulseTime
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.Message
import app.pulse.protocol.REACTION_IDS
import app.pulse.ui.EmberPalette
import app.pulse.ui.PulseAvatar
import app.pulse.ui.PulsePalette
import app.pulse.ui.pulseReactionGlyph
import app.pulse.ui.pulseReactionLabel

/**
 * Wave 1 wire-whitelist palette, now the R19-a reaction-id registry (web
 * REACTION_IDS): the sheet sends stable ids on the wire and renders each id
 * through the hand-drawn glyph map - no raw value is ever drawn.
 */
internal val QUICK_REACTIONS: List<String> = REACTION_IDS

/**
 * Wave 2 poll builder (spec §2.1): question ≤140 chars, 2–6 option rows with
 * add/remove (remove only when >2), Post disabled until the question is
 * non-blank AND ≥2 non-blank options. Server is single-choice + manual close.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun PollBuilderSheet(
    onDismiss: () -> Unit,
    onCreate: suspend (question: String, options: List<String>) -> Boolean,
) {
    var question by remember { mutableStateOf("") }
    var options by remember { mutableStateOf(listOf("", "")) }
    val scope = rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    val ready = question.isNotBlank() && options.count { it.isNotBlank() } >= 2

    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(PulseIcons.Poll, contentDescription = null, tint = PulsePalette.Emerald, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(8.dp))
                Text("New poll", fontSize = 17.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                Text(
                    "${question.length}/140",
                    fontSize = 11.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Text(
                "Live votes in this chat",
                fontSize = 12.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 2.dp),
            )
            Spacer(Modifier.height(10.dp))
            BasicField(
                value = question,
                onValueChange = { if (!busy && it.length <= 140) question = it },
                placeholder = "Ask a question…",
                modifier = Modifier.fillMaxWidth(),
            )
            Spacer(Modifier.height(8.dp))
            options.forEachIndexed { index, value ->
                Row(
                    Modifier.fillMaxWidth().padding(vertical = 3.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    BasicField(
                        value = value,
                        onValueChange = { next ->
                            if (!busy && next.length <= 80) {
                                options = options.toMutableList().also { it[index] = next }
                            }
                        },
                        placeholder = "Option ${index + 1}",
                        modifier = Modifier.weight(1f),
                    )
                    if (options.size > 2) {
                        IconButton(enabled = !busy, onClick = { options = options.filterIndexed { i, _ -> i != index } }) {
                            Icon(PulseIcons.X, contentDescription = "Remove option", modifier = Modifier.size(16.dp))
                        }
                    }
                }
            }
            if (options.size < 6) {
                TextButton(enabled = !busy, onClick = { options = options + "" }) {
                    Icon(PulseIcons.Plus, contentDescription = null, tint = PulsePalette.Emerald, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(4.dp))
                    Text("Add option", color = PulsePalette.Emerald)
                }
            }
            Spacer(Modifier.height(4.dp))
            Button(
                onClick = {
                    if (ready && !busy) {
                        val q = question.trim()
                        val choices = options.map { it.trim() }.filter { it.isNotBlank() }
                        busy = true
                        scope.launch {
                            try { if (onCreate(q, choices)) onDismiss() }
                            finally { busy = false }
                        }
                    }
                },
                enabled = ready && !busy,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text("Post poll")
            }
            Spacer(Modifier.height(28.dp))
        }
    }
}

/**
 * The long-press message sheet - Wave 0's reactions/reply/copy grown into the
 * full action surface (spec §2 row 4): edit, delete, pin, save, forward,
 * share, info, reply-in-thread. Every row is wired; conditional rows simply
 * don't render (no dead entries, no stubs).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun MessageActionSheet(
    message: Message,
    isMine: Boolean,
    canThread: Boolean,
    pinned: Boolean,
    onDismiss: () -> Unit,
    onReact: (String) -> Unit,
    onReply: () -> Unit,
    onReplyInThread: () -> Unit,
    onEdit: () -> Unit,
    onCopy: () -> Unit,
    onTogglePin: () -> Unit,
    onToggleSave: () -> Unit,
    onForward: () -> Unit,
    onShare: (() -> Unit)?,
    onDelete: (() -> Unit)?,
    onInfo: (() -> Unit)?,
    // ── Wave 7 ──
    onAddToBoard: (() -> Unit)? = null,
    onRemindMe: (() -> Unit)? = null,
    // ── R3-B item 6 - web "Convert to task" (text rows, thread roots only) ──
    onConvertToTask: (() -> Unit)? = null,
    /** Busy while the kanban round-trip runs - the row spins + disables. */
    taskPending: Boolean = false,
    // ── R1-W2F - F-MD-06 LLM translation (text rows only; server persists per language) ──
    onTranslate: (() -> Unit)? = null,
    /** iOS parity - an already-translated row re-labels the action. */
    alreadyTranslated: Boolean = false,
) {
    // Section 13 item 11 - audited, NOT protected: this ModalBottomSheet renders
    // action rows only (no message body/attachment), so the room surface's own
    // lease covers everything it shows.
    ModalBottomSheet(onDismissRequest = onDismiss, sheetState = rememberModalBottomSheetState()) {
        Row(
            Modifier.fillMaxWidth().padding(vertical = 10.dp),
            horizontalArrangement = Arrangement.SpaceEvenly,
        ) {
            QUICK_REACTIONS.forEach { id ->
                Surface(
                    shape = CircleShape,
                    color = MaterialTheme.colorScheme.surfaceVariant,
                    modifier = Modifier
                        .size(46.dp)
                        .clickable { onReact(id) },
                ) {
                    Box(contentAlignment = Alignment.Center, modifier = Modifier.size(46.dp)) {
                        Icon(
                            pulseReactionGlyph(id),
                            contentDescription = pulseReactionLabel(id),
                            tint = EmberPalette.Amber,
                            modifier = Modifier.size(22.dp),
                        )
                    }
                }
            }
        }
        Spacer(Modifier.height(4.dp))
        SheetAction(PulseIcons.Reply, "Reply", onReply)
        if (canThread) {
            SheetAction(PulseIcons.ChatBubble, "Reply in thread", onReplyInThread)
        }
        if (isMine && message.kind == Message.Kind.TEXT && message.imagePath == null && message.filePath == null) {
            SheetAction(PulseIcons.Pencil, "Edit", onEdit)
        }
        if (message.allowsDetachedInteractionBody && !message.isDeleted && (!message.viewOnce || isMine)) SheetAction(PulseIcons.Copy, "Copy", onCopy)
        // ── R1-W2F F-MD-06 - the message long-press menu's Translate entry ──
        onTranslate?.let {
            SheetAction(
                PulseIcons.Globe,
                if (alreadyTranslated) "Translate again" else "Translate",
                it,
            )
        }
        SheetAction(
            PulseIcons.Pin,
            if (pinned) "Unpin" else "Pin",
            onTogglePin,
        )
        if (message.canUseSavedLibrary) SheetAction(PulseIcons.Bookmark, "Save to library", onToggleSave)
        if (message.mayPrepareForward()) SheetAction(PulseIcons.ArrowRight, "Forward", onForward)
        onShare?.let { SheetAction(PulseIcons.ShareArrow, "Share", it) }
        onInfo?.let { SheetAction(PulseIcons.Info, "Info", it) }
        // ── Wave 7: message→kanban card + per-message reminder (web parity) ──
        if (message.kind == Message.Kind.TEXT && !message.isDeleted) {
            onAddToBoard?.let { SheetAction(PulseIcons.Columns, "Add to board", it) }
        }
        // R3-B item 6 - web chat-room.tsx:6372-6379: "Convert to task" for
        // TOP-LEVEL text rows (parentId === null), LoaderCircle while pending.
        // Checklist is the native stand-in for the web's lucide checklist glyph.
        if (message.kind == Message.Kind.TEXT && !message.isDeleted && message.threadRootId == null) {
            onConvertToTask?.let {
                SheetAction(PulseIcons.Checks, "Convert to task", it, busy = taskPending, enabled = !taskPending)
            }
        }
        onRemindMe?.let { SheetAction(PulseIcons.Clock, "Remind me…", it) }
        onDelete?.let {
            SheetAction(PulseIcons.Trash, "Delete", it, tint = PulsePalette.Rose)
        }
        Spacer(Modifier.height(28.dp))
    }
}

/**
 * Forward targets - every conversation, search-filterable, multi-select,
 * one "Send" re-POSTing the source into each chosen chat (spec §1.1 forward).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun ForwardSheet(
    conversations: List<Conversation>,
    onDismiss: () -> Unit,
    onSend: suspend (List<String>) -> Map<String, String>,
) {
    val scope = rememberCoroutineScope()
    var sending by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    var query by remember { mutableStateOf("") }
    var selected by remember { mutableStateOf(emptySet<String>()) }
    val filtered = conversations.filter { it.title.contains(query.trim(), ignoreCase = true) }

    // Section 13 item 11 - audited, NOT protected: a conversation picker only,
    // the forwarded message's content is never rendered here.
    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = rememberModalBottomSheetState(),
        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        contentColor = MaterialTheme.colorScheme.onSurface,
    ) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text("Forward to", fontSize = 17.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
            TextButton(
                onClick = {
                    if (!sending && selected.isNotEmpty()) {
                        val targets = selected.toList()
                        sending = true; error = null
                        scope.launch {
                            try {
                                val failed = onSend(targets)
                                selected = failed.keys
                                if (failed.isEmpty()) onDismiss()
                                else error = "${failed.size} weren't queued. ${failed.values.first()}"
                            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (failure: Exception) {
                                error = failure.message ?: "Forward wasn't queued. Try again."
                            } finally { sending = false }
                        }
                    }
                },
                enabled = selected.isNotEmpty() && !sending,
            ) {
                Text(if (sending) "Queueing…" else "Send" + if (selected.size > 1) " (${selected.size})" else "")
            }
        }
        error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.padding(horizontal = 16.dp)) }
        BasicField(
            value = query,
            onValueChange = { query = it },
            placeholder = "Search chats",
            modifier = Modifier
                .fillMaxWidth()
                .padding(horizontal = 16.dp, vertical = 6.dp),
        )
        LazyColumn(
            Modifier
                .fillMaxWidth()
                .height(360.dp)
                .padding(bottom = 20.dp),
        ) {
            items(filtered, key = { it.id }) { conv ->
                val isSelected = conv.id in selected
                Row(
                    Modifier
                        .fillMaxWidth()
                        .background(if (isSelected) MaterialTheme.colorScheme.primaryContainer else Color.Transparent)
                        .selectable(
                            selected = isSelected,
                            enabled = !sending,
                            role = androidx.compose.ui.semantics.Role.Checkbox,
                        ) {
                            selected = if (isSelected) selected - conv.id else selected + conv.id
                        }
                        .padding(horizontal = 16.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    PulseAvatar(
                        name = conv.title,
                        colorHex = conv.accentColor,
                        size = 40.dp,
                        isGroup = conv.isGroupish,
                    )
                    Column(Modifier.weight(1f)) {
                        Text(
                            conv.title,
                            style = MaterialTheme.typography.bodyLarge,
                            color = if (isSelected) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurface,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                        conv.lastMessagePreview?.takeIf { it.isNotBlank() }?.let {
                            Text(
                                it,
                                style = MaterialTheme.typography.bodySmall,
                                color = if (isSelected) MaterialTheme.colorScheme.onPrimaryContainer else MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }
                    Box(
                        Modifier
                            .size(22.dp)
                            .clip(CircleShape)
                            .padding(2.dp)
                            .clip(CircleShape),
                        contentAlignment = Alignment.Center,
                    ) {
                        if (isSelected) {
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
        }
    }
}

/**
 * Read-only message info (own messages): exact current-membership observations
 * distinguish "Seen by" from "No read confirmation" (no device-delivery ACK exists)
 * plus the full reaction roster with resolved names.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
internal fun MessageInfoSheet(
    message: Message,
    conversation: Conversation?,
    viewerId: String?,
    showReceipts: Boolean,
    exactReaders: List<String>?,
    onDismiss: () -> Unit,
) {
    val createdAtMs = PulseTime.epochMs(message.createdAt)
    val readers = app.pulse.domain.sync.messageInfoReaders(conversation?.members.orEmpty(), viewerId,
        message.authorId, createdAtMs, exactReaders.orEmpty())
    val seenBy = readers.seenBy
    val deliveredTo = readers.unconfirmed
    val nameOf = { id: String ->
        conversation?.members?.firstOrNull { it.id == id }?.name ?: id
    }

    // Section 13 item 11 - audited, NOT protected: delivery metadata only
    // (timestamps/reactions/reader names), never the message body or attachment.
    ModalBottomSheet(
        onDismissRequest = onDismiss,
        sheetState = rememberModalBottomSheetState(),
        containerColor = MaterialTheme.colorScheme.surfaceContainerLow,
        contentColor = MaterialTheme.colorScheme.onSurface,
    ) {
        Text(
            "Message info",
            fontSize = 17.sp,
            fontWeight = FontWeight.Bold,
            modifier = Modifier.padding(horizontal = 20.dp, vertical = 6.dp),
        )
        LazyColumn(Modifier.fillMaxWidth().height(380.dp).padding(bottom = 24.dp)) {
            item {
                SectionLabel(if (message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) "Queued" else "Sent")
                Text(
                    PulseTime.shortLabel(message.createdAt) + " · " + PulseTime.clock(message.createdAt),
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 20.dp),
                )
                if (message.editedAt != null) {
                    Text(
                        "Edited " + PulseTime.shortLabel(message.editedAt),
                        fontSize = 12.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(horizontal = 20.dp, vertical = 2.dp),
                    )
                }
            }
            if (!showReceipts) {
                item { EmptyHint("Read receipts are turned off.") }
            } else if (message.hasUnrevealedMask) {
                item { EmptyHint("Read receipts are hidden until the sender reveals their identity.") }
            } else if (exactReaders == null && !message.id.startsWith(app.pulse.domain.model.TEMP_MESSAGE_PREFIX)) {
                item { EmptyHint("Read receipts are not available right now.") }
            } else {
                item {
                    SectionLabel("Seen by · ${seenBy.size}")
                }
                if (seenBy.isEmpty()) {
                    item { EmptyHint("No read receipts yet") }
                } else {
                    items(seenBy, key = { "seen-" + it.id }) { member ->
                        MemberRow(member, check = true)
                    }
                }
                item { SectionLabel("No read confirmation · ${deliveredTo.size}") }
                if (deliveredTo.isEmpty()) {
                    item { EmptyHint(if (seenBy.isEmpty()) "No recipient information" else "Everyone has seen this message") }
                } else {
                    items(deliveredTo, key = { "del-" + it.id }) { member ->
                        MemberRow(member, check = false)
                    }
                }
            }
            item { SectionLabel("Reactions · ${message.reactions.size}") }
            if (message.reactions.isEmpty()) {
                item { EmptyHint("No reactions yet") }
            } else {
                items(message.reactions, key = { it.emoji + it.userId }) { reaction ->
                    Row(
                        Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 6.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        Text(reaction.emoji, fontSize = 18.sp)
                        Text(
                            nameOf(reaction.userId),
                            fontSize = 14.sp,
                            maxLines = 1,
                            overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SectionLabel(label: String) {
    Text(
        label.uppercase(),
        fontSize = 11.sp,
        fontWeight = FontWeight.SemiBold,
        letterSpacing = 0.8.sp,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier.padding(horizontal = 20.dp, vertical = 8.dp),
    )
}

@Composable
private fun EmptyHint(text: String) {
    Text(
        text,
        fontSize = 13.sp,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier.padding(horizontal = 20.dp, vertical = 2.dp),
    )
}

@Composable
private fun MemberRow(member: ConversationMember, check: Boolean) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        PulseAvatar(name = member.name, colorHex = member.color, size = 32.dp)
        Text(
            member.name,
            fontSize = 14.sp,
            modifier = Modifier.weight(1f),
            maxLines = 1,
            overflow = TextOverflow.Ellipsis,
        )
        if (check) {
            PulseCheckCheck(
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier.size(16.dp).semantics { contentDescription = "Read confirmed" },
            )
        } else {
            Icon(PulseIcons.Clock, contentDescription = "No read confirmation", tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(14.dp))
        }
    }
}

/** All pinned rows of the room - tap to jump-scroll to the pin.
 *
 * Section 13 item 11 - pinned rows render message content inside a Dialog,
 * which owns a SEPARATE window the room's activity-window FLAG_SECURE never
 * covers: [secure] carries the SAME room screen-privacy state the room surface
 * leases with and the dialog window holds its own lease while open. */
@Composable
internal fun PinsDialog(
    pins: List<Message>,
    secure: Boolean,
    onJump: (Message) -> Unit,
    onDismiss: () -> Unit,
) {
    Dialog(onDismissRequest = onDismiss) {
        app.pulse.ui.security.SecureDialogWindowProtection(secure)
        Surface(shape = RoundedCornerShape(20.dp), color = MaterialTheme.colorScheme.surface) {
            Column(Modifier.padding(18.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(PulseIcons.Pin, contentDescription = null, tint = PulsePalette.Amber, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(8.dp))
                    Text("Pinned messages", fontSize = 16.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                    IconButton(onClick = onDismiss) {
                        Icon(PulseIcons.X, contentDescription = "Close", modifier = Modifier.size(18.dp))
                    }
                }
                LazyColumn(
                    Modifier
                        .fillMaxWidth()
                        .height(340.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    items(pins, key = { it.id }) { pin ->
                        Surface(
                            shape = RoundedCornerShape(12.dp),
                            color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { onJump(pin) },
                        ) {
                            Column(Modifier.padding(10.dp)) {
                                Text(
                                    // Section-5 anonymity audit: pins obey the anon mask.
                                    pin.displayAuthorName,
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.SemiBold,
                                    color = PulsePalette.Emerald,
                                )
                                Text(
                                    pin.interactionPreview ?: pin.body.ifBlank { if (pin.imagePath != null) "Photo" else "Document - ${pin.fileName ?: "file"}" },
                                    fontSize = 13.sp,
                                    maxLines = 2,
                                    overflow = TextOverflow.Ellipsis,
                                )
                                Text(
                                    PulseTime.dayChip(pin.createdAt) + " · " + PulseTime.clock(pin.createdAt),
                                    fontSize = 11.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                        }
                    }
                }
            }
        }
    }
}

/** Delete confirmation: soft-delete tombstones render "Message deleted".
 *
 * Section 13 item 11 - audited, NOT protected: this AlertDialog shows only
 * generic copy, never message content, so the room surface's existing lease
 * (when the room's screen privacy is on) is the only one required. */
@Composable
internal fun DeleteMessageDialog(
    message: Message,
    onConfirm: () -> Unit,
    onDismiss: () -> Unit,
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Delete message?") },
        text = {
            Text(
                "This message will be deleted for everyone. It shows as \u201CMessage deleted\u201D afterwards.",
            )
        },
        confirmButton = {
            TextButton(onClick = onConfirm) {
                Text("Delete", color = PulsePalette.Rose)
            }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

/** Rounded one-line text field - forward-sheet search + room search share it. */
@Composable
internal fun BasicField(
    value: String,
    onValueChange: (String) -> Unit,
    placeholder: String,
    modifier: Modifier = Modifier,
    leading: @Composable (() -> Unit)? = null,
) {
    Row(
        modifier
            .clip(RoundedCornerShape(12.dp))
            .padding(0.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Row(
            Modifier
                .weight(1f)
                .clip(RoundedCornerShape(12.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.55f))
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            leading?.invoke()
            BasicTextField(
                value = value,
                onValueChange = onValueChange,
                singleLine = true,
                textStyle = MaterialTheme.typography.bodyMedium.copy(color = MaterialTheme.colorScheme.onSurface),
                modifier = Modifier.weight(1f),
                decorationBox = { inner ->
                    Box {
                        if (value.isEmpty()) {
                            Text(
                                placeholder,
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        inner()
                    }
                },
            )
        }
    }
}

@Composable
internal fun SheetAction(
    icon: ImageVector,
    label: String,
    onClick: () -> Unit,
    tint: androidx.compose.ui.graphics.Color = MaterialTheme.colorScheme.primary,
    /** R3-B item 6 - disabled row (web GlassMenuItem disabled parity). */
    enabled: Boolean = true,
    /** Swap the leading glyph for a spinner while the action round-trips. */
    busy: Boolean = false,
) {
    Row(
        Modifier
            .fillMaxWidth()
            .clickable(enabled = enabled, onClick = onClick)
            .alpha(if (enabled) 1f else 0.55f)
            .padding(horizontal = 24.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (busy) {
            androidx.compose.material3.CircularProgressIndicator(
                modifier = Modifier.size(22.dp),
                strokeWidth = 2.dp,
                color = tint,
            )
        } else {
            Icon(icon, contentDescription = null, tint = tint)
        }
        Spacer(Modifier.width(16.dp))
        Text(label, fontSize = 16.sp)
    }
}

/** Highlight the first matched substring - same rhythm as the chats search. */
internal fun snippetAnnotated(content: String, query: String): AnnotatedString {
    val q = query.trim()
    if (q.isEmpty()) return buildAnnotatedString { append(content) }
    val idx = content.lowercase().indexOf(q.lowercase())
    if (idx < 0) return buildAnnotatedString { append(content) }
    return buildAnnotatedString {
        append(content.substring(0, idx))
        withStyle(
            SpanStyle(
                background = PulsePalette.Emerald.copy(alpha = 0.25f),
                color = PulsePalette.EmeraldDeep,
                fontWeight = FontWeight.SemiBold,
            ),
        ) {
            append(content.substring(idx, (idx + q.length).coerceAtMost(content.length)))
        }
        append(content.substring((idx + q.length).coerceAtMost(content.length)))
    }
}

/**
 * Double-check "seen" glyph - material-icons-extended is deliberately kept off
 * the classpath (APK size, minify disabled), so the two-stroke check is drawn
 * natively. Same silhouette as the extended-icons CheckCheck.
 */
@Composable
internal fun PulseCheckCheck(tint: Color, modifier: Modifier = Modifier) {
    Canvas(modifier) {
        val stroke = Stroke(
            width = size.width * 0.14f,
            cap = StrokeCap.Round,
            join = StrokeJoin.Round,
        )
        val first = Path().apply {
            moveTo(size.width * 0.02f, size.height * 0.55f)
            lineTo(size.width * 0.30f, size.height * 0.82f)
            lineTo(size.width * 0.72f, size.height * 0.22f)
        }
        drawPath(first, tint, style = stroke)
        val second = Path().apply {
            moveTo(size.width * 0.36f, size.height * 0.55f)
            lineTo(size.width * 0.62f, size.height * 0.82f)
            lineTo(size.width * 0.98f, size.height * 0.22f)
        }
        drawPath(second, tint, style = stroke)
    }
}
