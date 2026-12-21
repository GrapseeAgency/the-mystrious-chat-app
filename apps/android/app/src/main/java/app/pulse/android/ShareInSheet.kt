package app.pulse.android

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.LocalTextStyle
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Text
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import app.pulse.domain.model.Conversation
import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.LocalPulseUiTheme
import app.pulse.ui.PulseAvatar
import app.pulse.ui.pulseAuthoredChromeDp
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.ensureActive

/**
 * R10-a/R42 - the share-in payload. Text rides [text]; a photo or document
 * rides its PREPARED data URL ([dataUrl]) from the durable share-in inbox -
 * never a revocable content:// grant. [kind] is "text" | "image" | "file".
 */
data class ShareInPayload(
    val text: String? = null,
    val stream: android.net.Uri? = null,
    val id: String = java.util.UUID.randomUUID().toString(),
    val kind: String = if (stream != null) "image" else "text",
    val dataUrl: String? = null,
    val fileName: String? = null,
    val fileSize: Long? = null,
) {
    val isImage: Boolean get() = kind == "image" || (kind == "text" && stream != null)
    val isDocument: Boolean get() = kind == "file"
    val isText: Boolean get() = !text.isNullOrBlank()

    companion object {
        /** An inbox entry is already prepared; no URI grant is involved. */
        fun from(entry: ShareInInbox.Entry) = ShareInPayload(
            id = entry.id, kind = entry.kind, text = entry.text,
            dataUrl = entry.dataUrl, fileName = entry.fileName, fileSize = entry.fileSize)
    }
}

/**
 * R10-a - picker + sender state for the share-in sheet. The conversation list
 * is the SAME live source the chats surface uses (repo.observeConversations);
 * every share goes through the EXISTING durable staging pipeline
 * (repo.queueSharedImage / queueSharedDocument / SendMessageUseCase). Raw
 * bytes commit before upload; no room attachment draft is overwritten. Only
 * a durable queue success (or the user's explicit Remove) consumes the
 * inbox entry.
 */
@HiltViewModel
class ShareInViewModel @Inject constructor(
    private val repo: PulseRepository,
) : ViewModel() {

    val conversations: StateFlow<List<Conversation>> = repo.observeConversations()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    sealed interface Progress {
        data object Idle : Progress
        data object Sending : Progress
        data class Failed(val message: String) : Progress
    }

    fun delivery() = app.pulse.domain.sync.SharedContentDelivery(repo)
}

/**
 * R10-a - the share-in sheet at shell level (ModalBottomSheet, the house
 * sheet idiom). Lists recent conversations; picking one queues the prepared
 * payload through the durable pipeline above, then opens the room so the
 * send is visible.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ShareInSheet(
    payload: ShareInPayload,
    onDismiss: () -> Unit,
    onOpenRoom: (String) -> Unit,
    onConsumed: () -> Unit = {},
    onRemoved: () -> Unit = {},
    viewModel: ShareInViewModel = hiltViewModel(),
) {
    androidx.compose.runtime.key(payload.id) {
        OwnedShareInSheet(payload, onDismiss, onOpenRoom, onConsumed, onRemoved, viewModel)
    }
}


/** Keep Remove close when at least a recipient remains reachable; in a
 * shorter window keep all controls in the same scroll, not behind the inset. */
internal data class ShareSheetViewport(val pinRemove: Boolean, val bottomPaddingPx: Int)

internal fun shareSheetViewport(
    availablePx: Int,
    removePx: Int,
    recipientPx: Int,
    normalBottomPx: Int,
): ShareSheetViewport {
    val remaining = availablePx.toLong() - removePx - recipientPx
    return if (remaining >= 0) {
        ShareSheetViewport(true, minOf(normalBottomPx.toLong(), remaining).toInt())
    } else ShareSheetViewport(false, 0)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun OwnedShareInSheet(payload: ShareInPayload, onDismiss: () -> Unit, onOpenRoom: (String) -> Unit, onConsumed: () -> Unit, onRemoved: () -> Unit, viewModel: ShareInViewModel) {
    val conversations by viewModel.conversations.collectAsStateWithLifecycle()
    val delivery = remember { viewModel.delivery() }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var progress by remember { mutableStateOf<ShareInViewModel.Progress>(ShareInViewModel.Progress.Idle) }
    var sendingTo by remember { mutableStateOf<String?>(null) }
    val current = delivery.isCurrent()
    LaunchedEffect(current) { if (!current) onDismiss() }
    if (!current) return

    val colors = MaterialTheme.colorScheme
    val theme = LocalPulseUiTheme.current
    val seasonal = theme.isSeasonal
    val sending = progress is ShareInViewModel.Progress.Sending
    val rowShape = RoundedCornerShape(14.dp)
    ModalBottomSheet(
        containerColor = if (seasonal) colors.surface else colors.surfaceContainerLow,
        contentColor = colors.onSurface,
        onDismissRequest = { if (progress !is ShareInViewModel.Progress.Sending) onDismiss() },
        sheetState = rememberModalBottomSheetState(
            confirmValueChange = { value ->
                value != androidx.compose.material3.SheetValue.Hidden || progress !is ShareInViewModel.Progress.Sending
            },
        ),
    ) {
        val heightCap = pulseAuthoredChromeDp(530f)
        BoxWithConstraints(Modifier.fillMaxWidth().heightIn(max = heightCap).padding(horizontal = 20.dp)) {
            val density = LocalDensity.current
            val footerStyle = LocalTextStyle.current.merge(TextStyle(fontSize = 13.sp))
            val footerCaption = "Remove this share"
            val footerText = rememberTextMeasurer().measure(AnnotatedString(footerCaption), footerStyle,
                constraints = Constraints(maxWidth = constraints.maxWidth)).size.height
            val layout = with(density) {
                shareSheetViewport(maxHeight.roundToPx(), maxOf(48.dp.roundToPx(), footerText + 2 * 12.dp.roundToPx()),
                    58.dp.roundToPx(), 30.dp.roundToPx())
            }
            val listState = remember { LazyListState() }
            val removeInk = if (sending) colors.onSurfaceVariant else colors.error
            Column(Modifier.fillMaxWidth().padding(bottom = with(density) { layout.bottomPaddingPx.toDp() })) {
                LazyColumn(
                    state = listState,
                    modifier = Modifier.fillMaxWidth().weight(1f, fill = false),
                ) {
                    item(key = "share-preview") {
                        Column {
                            Text("Share to", fontWeight = FontWeight.Bold, fontSize = 17.sp)
                            Spacer(Modifier.height(4.dp))
                            Text(
                                when {
                                    payload.isImage -> "Photo"
                                    payload.isDocument -> payload.fileName ?: "Document"
                                    else -> payload.text.orEmpty().take(120)
                                },
                                fontSize = 12.5.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                maxLines = 2,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Spacer(Modifier.height(10.dp))
                        }
                    }
                    (progress as? ShareInViewModel.Progress.Failed)?.let { failure ->
                        item(key = "share-delivery-error") {
                            Text(
                                failure.message,
                                fontSize = 12.5.sp,
                                color = if (seasonal) colors.onErrorContainer else colors.error,
                                modifier = if (seasonal) Modifier
                                    .padding(bottom = 8.dp)
                                    .fillMaxWidth()
                                    .background(colors.errorContainer, rowShape)
                                    .padding(12.dp)
                                else Modifier.padding(bottom = 8.dp),
                            )
                        }
                    }
                    if (conversations.isEmpty()) {
                        item(key = "share-no-recipients") {
                            Text(
                                "No conversations yet - create one from the Chats tab.",
                                fontSize = 13.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                                modifier = (if (seasonal) Modifier.fillMaxWidth().background(colors.surfaceContainer, rowShape)
                                    .border(1.dp, colors.outlineVariant, rowShape).padding(horizontal = 12.dp)
                                else Modifier).padding(vertical = 18.dp),
                            )
                        }
                    }
                    itemsIndexed(conversations, key = { _, conversation -> "share-recipient:" + conversation.id }) { index, conversation ->
                        if (seasonal && index > 0) Spacer(Modifier.height(6.dp))
                        val busy = sendingTo == conversation.id && sending
                        val rowFill = if (busy) colors.secondaryContainer else colors.surfaceContainer
                        val rowInk = if (busy) colors.onSecondaryContainer else colors.onSurface
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .heightIn(min = 48.dp)
                                .then(if (seasonal) Modifier.clip(rowShape)
                                    .background(rowFill)
                                    .border(1.dp, if (busy) colors.secondary else colors.outlineVariant, rowShape)
                                else Modifier)
                                .clickable(enabled = !sending, role = Role.Button) {
                                    if (progress is ShareInViewModel.Progress.Sending) return@clickable
                                    sendingTo = conversation.id
                                    progress = ShareInViewModel.Progress.Sending
                                    scope.launch {
                                        try {
                                            // R42 - the payload's bytes were prepared at share
                                            // arrival (inbox); delivery only queues them durably.
                                            val result = when {
                                                payload.isDocument -> delivery.document(
                                                    conversation.id,
                                                    checkNotNull(payload.dataUrl),
                                                    checkNotNull(payload.fileName),
                                                    payload.fileSize ?: 0L,
                                                )
                                                payload.isImage -> delivery.image(conversation.id) {
                                                    Result.success(checkNotNull(payload.dataUrl))
                                                }
                                                else -> delivery.text(conversation.id, payload.text.orEmpty())
                                            }
                                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                            if (!delivery.isCurrent()) return@launch
                                            result.fold(onSuccess = { onOpenRoom(conversation.id); onConsumed() },
                                                onFailure = { progress = ShareInViewModel.Progress.Failed(it.message ?: "Couldn't queue this share. Retry when ready.") })
                                        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled
                                        } catch (failure: Exception) {
                                            if (delivery.isCurrent()) progress = ShareInViewModel.Progress.Failed(failure.message ?: "Couldn't queue this share")
                                        }
                                    }
                                }
                                .padding(horizontal = if (seasonal) 10.dp else 0.dp, vertical = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            PulseAvatar(
                                name = conversation.title,
                                colorHex = conversation.avatar,
                                size = 38.dp,
                                isGroup = conversation.kind == Conversation.Kind.GROUP,
                            )
                            Spacer(Modifier.width(12.dp))
                            Column(Modifier.weight(1f)) {
                                Text(conversation.title, fontSize = 14.5.sp, fontWeight = FontWeight.Medium,
                                    color = if (seasonal) rowInk else colors.onSurface, maxLines = 1,
                                    overflow = TextOverflow.Ellipsis)
                                conversation.lastMessagePreview?.let { preview ->
                                    Text(
                                        preview,
                                        fontSize = 12.sp,
                                        color = if (seasonal && busy) rowInk else colors.onSurfaceVariant,
                                        maxLines = 1,
                                        overflow = TextOverflow.Ellipsis,
                                    )
                                }
                            }
                            if (busy) {
                                Spacer(Modifier.width(8.dp))
                                CircularProgressIndicator(Modifier.size(18.dp),
                                    color = if (seasonal) rowInk else colors.primary, strokeWidth = 2.dp)
                            }
                        }
                        if (!seasonal) HorizontalDivider(color = colors.outlineVariant.copy(alpha = 0.35f))
                    }
                    if (!layout.pinRemove) {
                        item(key = "share-remove") {
                            ShareRemoveAction(footerCaption, footerStyle, removeInk, sending, onRemoved)
                        }
                    }
                }
                if (layout.pinRemove) {
                    ShareRemoveAction(footerCaption, footerStyle, removeInk, sending, onRemoved)
                }
            }
        }
    }
}

// Explicit Remove still consumes the inbox entry only when the user taps it.
@Composable
private fun ShareRemoveAction(caption: String, style: TextStyle, ink: Color, sending: Boolean, onRemoved: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 48.dp)
            .clickable(enabled = !sending, role = Role.Button) { onRemoved() }
            .padding(vertical = 12.dp),
        horizontalArrangement = Arrangement.Center,
    ) {
        Text(caption, style = style, color = ink)
    }
}
