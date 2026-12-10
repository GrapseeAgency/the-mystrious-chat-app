package app.pulse.feature.chat

import androidx.lifecycle.repeatOnLifecycle
import app.pulse.domain.model.PulseApiException
import app.pulse.domain.sync.threadRootAvailable
import app.pulse.domain.sync.threadAccessDenied
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.distinctUntilChanged
import app.pulse.ui.PulseIcons
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import app.pulse.ui.roomConfirmationInk
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.sync.withLock
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import app.pulse.ui.text.SensitiveClipboard
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import app.pulse.core.fx.PulseFx
import app.pulse.core.media.PulseMedia
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.Message
import app.pulse.domain.model.TEMP_MESSAGE_PREFIX
import app.pulse.domain.model.unavailableInteraction
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.sync.withReadScopeExpiry
import app.pulse.domain.usecase.SendMessageUseCase
import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.PulseMotion
import app.pulse.ui.PulsePalette
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

/**
 * Thread state holder - the parent (top-level) message plus its replies
 * (asc). Send rides the ordinary wire path with `parentId = rootId` (spec
 * §1.1: threads are ordinary sends, ONE level deep, never conflated with
 * replyToId); the optimistic echo lands in Room and streams back through
 * the thread flow. Thread replies share the durable outbox with the main room.
 */
@HiltViewModel
class ThreadViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    repository: PulseRepository,
    /** The ONE active voice player - room + thread share the singleton. */
    val voicePlayer: VoicePlayer,
) : ViewModel() {
    private val repo = repository.boundToCurrentAccount()
    private val documentRepository = repository.boundChatDocuments()
    private var documentJob: kotlinx.coroutines.Job? = null
    private val pollRepository = repository.boundPolls()
    private var pollJob: kotlinx.coroutines.Job? = null

    val conversationId: String = savedStateHandle.get<String>("conversationId").orEmpty()
    val rootId: String = savedStateHandle.get<String>("rootId").orEmpty()
    val initialJumpMessageId: String? = savedStateHandle.get<String>("jumpMessageId")

    data class UiState(
        val loading: Boolean = false,
        val unavailable: Boolean = false,
        val draft: String = "",
        val sending: Boolean = false,
        val error: String? = null,
        val connected: Boolean? = null,
        val notice: RoomNotice? = null,
        val downloadingFileId: String? = null,
        val updatingPollId: String? = null,
        val openedFile: FileReady? = null,
        val loadedReplyIds: Set<String>? = null,
        val window: app.pulse.domain.sync.MessageWindow? = null,
        // Exact cached target is not a complete server reply inventory.
        val offlineJumpId: String? = null,
    )

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    /** The thread root - rehydrated from Room, refreshed by loadThread. */
    val parent: StateFlow<Message?> = combine(repo.observeMessage(conversationId, rootId),
        _state.map { it.unavailable }.distinctUntilChanged(), repo.observeThreadAccessDenied(rootId)) { row, denied, persistedDenial ->
            if (denied || persistedDenial) null else row?.takeIf { threadRootAvailable(it, conversationId, rootId) }
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    /** R3-B item 2 - the room summary; its roster drives @mention highlight. */
    val conversation: StateFlow<Conversation?> = repo.observeConversations()
        .map { list -> list.firstOrNull { it.id == conversationId } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    /** Replies asc - live Room flow (realtime appends ride message:new upserts). */
    val replies: StateFlow<List<Message>> = combine(_state.map { it.window?.messages?.map { message -> message.id } }.distinctUntilChanged()
        .flatMapLatest { ids -> repo.observeThreadWindow(rootId, ids) }, parent) { rows, root ->
        if (root == null || root.isDeleted) emptyList() else rows
    }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val failedReplies = repo.observeFailedThreadReplies(conversationId, rootId)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val personalScreenPrivacy = repo.observePersonalScreenPrivacy(conversationId)
        .stateIn(viewModelScope, SharingStarted.Eagerly, app.pulse.domain.model.PersonalScreenPrivacy())

    private val _sharedScreenPrivacy = MutableStateFlow<Boolean?>(null)
    private val screenPrivacyFence = java.util.concurrent.atomic.AtomicLong()
    val sharedScreenPrivacy = _sharedScreenPrivacy.asStateFlow()

    suspend fun refreshScreenPrivacy() {
        val revision = screenPrivacyFence.incrementAndGet()
        val target = threadRepository
        val epoch = target.attachmentSessionKey()
        if (epoch == null || repo.attachmentSessionKey() != epoch) {
            _sharedScreenPrivacy.value = null
            return
        }
        val response = target.groupMeta(conversationId)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (screenPrivacyFence.get() == revision) {
            _sharedScreenPrivacy.value = response.getOrNull()?.screenPrivacy
                ?.takeIf { target.attachmentSessionKey() == epoch && repo.attachmentSessionKey() == epoch }
        }
    }

    fun invalidateScreenPrivacy() {
        screenPrivacyFence.incrementAndGet()
        _sharedScreenPrivacy.value = null
    }

    private val recoveryActions = mutableSetOf<String>()

    fun recoverReply(clientId: String, discard: Boolean) {
        if (!discard && (_state.value.unavailable || !threadRootAvailable(parent.value, conversationId, rootId))) return
        if (!recoveryActions.add(clientId)) return
        viewModelScope.launch {
            try {
                val result = if (discard) repo.discardFailedThreadReply(conversationId, rootId, clientId)
                    else repo.retryThreadReply(conversationId, rootId, clientId)
                result.onFailure { notify(it.message ?: "Couldn't update this saved reply", isError = true) }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                notify(failure.message ?: "Couldn't update this saved reply", isError = true)
            } finally {
                recoveryActions.remove(clientId)
            }
        }
    }

    private val unreadScopeSnapshot = MutableStateFlow<app.pulse.domain.model.ReadScopeState?>(null)
    private var scopeAnchorCaptured = false
    private val firstUnread = MutableStateFlow<String?>(null)
    val firstUnreadMessageId: StateFlow<String?> = firstUnread.asStateFlow()
    val unreadCount: StateFlow<Int?> = unreadScopeSnapshot.withReadScopeExpiry()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)
    private val threadRepository = repo.boundToCurrentAccount()
    internal val threadAttachmentRepository: PulseRepository get() = threadRepository
    private val unreadRefresh = app.pulse.domain.sync.CoalescedRefresh(viewModelScope) {
        val epoch = threadRepository.attachmentSessionKey()
        val result = threadRepository.readScopeState(conversationId, threadId = rootId)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (threadRepository.attachmentSessionKey() == epoch) {
            result.getOrNull()?.let { next ->
                unreadScopeSnapshot.value = next
                if (!scopeAnchorCaptured) { scopeAnchorCaptured = true; firstUnread.value = next.firstUnreadMessageId }
            }
            if ((result.exceptionOrNull() as? app.pulse.domain.model.PulseApiException)?.status in setOf(400, 403, 404, 410)) {
                unreadScopeSnapshot.value = null
            }
        }
    }
    private fun refreshUnread() = unreadRefresh.request()

    private var viewportCenter: app.pulse.domain.sync.MessageHistoryCursor? = null
    private var followTail = true
    fun viewport(firstId: String?, atTail: Boolean) {
        followTail = atTail
        viewportCenter = replies.value.firstOrNull { it.id == firstId && !it.id.startsWith("local_") }
            ?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) }
    }
    private val windowMutex = kotlinx.coroutines.sync.Mutex()
    private val threadRefresh = app.pulse.domain.sync.CoalescedRefresh(viewModelScope) { reloadThread() }

    private var composerRevision = 0L
    private var threadDraftToken: app.pulse.domain.model.ComposerDraftToken? = null

    init {
        viewModelScope.launch {
            repo.observeThreadDraft(conversationId, rootId).collect { snapshot ->
                val currentToken = repo.captureThreadDraftToken(conversationId, rootId)
                if (snapshot.revision == currentToken?.revision) {
                    threadDraftToken = currentToken
                    if (snapshot.saveFailed) notify("Couldn't save this draft. Keep this thread open and edit to retry.", isError = true)
                    val restoredText = snapshot.text
                    if (restoredText != null && restoredText != _state.value.draft) {
                        composerRevision++
                        _state.value = _state.value.copy(draft = restoredText)
                    }
                }
            }
        }
        retry()
        viewModelScope.launch {
            repo.observeReadStateRevision(conversationId).collect { refreshUnread() }
        }
        viewModelScope.launch {
            repo.observeConnected().collect { connected ->
                _state.value = _state.value.copy(connected = connected)
                if (connected) retry()
            }
        }
        viewModelScope.launch {
            repo.events().collect { event ->
                val changedRoom = when (event) {
                    is PulseEvent.MessageRead -> event.conversationId
                    is PulseEvent.MessageReceived -> event.conversationId
                    is PulseEvent.MessageUpdated -> event.conversationId
                    is PulseEvent.MessageDeleted -> event.conversationId
                    else -> null
                }
                if (changedRoom == conversationId) { refreshUnread(); threadRefresh.request() }
                if (event is PulseEvent.SettingsChanged) invalidateScreenPrivacy()
                if (event is PulseEvent.OutboxDropped && event.conversationId == conversationId && event.threadRootId == rootId) {
                    _state.value = _state.value.copy(
                        notice = RoomNotice(event.reason, isError = true),
                    )
                }
            }
        }
    }


    fun changeDraft(value: String) {
        if (value.length > SendMessageUseCase.MAX_LENGTH) {
            notify("Replies are limited to ${SendMessageUseCase.MAX_LENGTH} characters", isError = true)
            return
        }
        composerRevision++
        threadDraftToken = repo.stageThreadDraft(conversationId, rootId, value)
        _state.value = _state.value.copy(draft = value)
    }

    /** Clear only the submitted revision, after persistence/acknowledgement. */
    fun send() {
        val state = _state.value
        if (state.sending || state.unavailable || state.draft.isBlank() || !threadRootAvailable(parent.value, conversationId, rootId)) return
        val revision = composerRevision
        val token = threadDraftToken ?: return
        _state.value = state.copy(sending = true)
        viewModelScope.launch {
            try {
                val result = SendMessageUseCase(repo)(conversationId, state.draft, parentId = rootId, draftToken = token)
                result.onSuccess { receipt ->
                    if (composerRevision == revision) { composerRevision++; _state.value = _state.value.copy(draft = "") }
                    if (!receipt.message.id.startsWith(TEMP_MESSAGE_PREFIX)) PulseFx.fire(PulseFx.BurstKind.BURST, count = 26)
                }.onFailure { failure ->
                    _state.value = _state.value.copy(notice = RoomNotice(failure.message ?: "Reply was not queued; your draft is kept", isError = true))
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                _state.value = _state.value.copy(notice = RoomNotice("Reply was not confirmed; check Outbox before resending", isError = true))
            } finally { _state.value = _state.value.copy(sending = false) }
        }
    }

    fun retry() {
        refreshUnread()
        threadRefresh.request()
    }

    fun pageReplies(earlier: Boolean) {
        if (_state.value.loading) return
        viewModelScope.launch { loadWindow(if (earlier) -1 else 1) }
    }

    private suspend fun reloadThread() = loadWindow(0)

    private suspend fun loadWindow(direction: Int) = windowMutex.withLock {
        _state.value = _state.value.copy(loading = true, error = null, offlineJumpId = null)
        try {
            val previous = _state.value.window
            val anchor = if (direction == 0 && _state.value.loadedReplyIds == null) initialJumpMessageId else null
            val middle = previous?.messages?.let { it.getOrNull(it.size / 2) }
            val center = if (direction == 0 && anchor == null && previous != null && (!followTail || previous.hasNewer))
                viewportCenter ?: middle?.let { app.pulse.domain.sync.MessageHistoryCursor(it.id, it.createdAt) } else null
            val page = threadRepository.threadWindow(conversationId, rootId, anchorId = anchor,
                before = if (direction < 0) previous?.older else null,
                after = if (direction > 0) previous?.newer else null, center = center)
            val root = checkNotNull(page.parent)
            val loadedReplies = page.messages
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!threadRootAvailable(root, conversationId, rootId)) throw PulseApiException("NOT_FOUND", "This thread is no longer available", 410)
            val now = System.currentTimeMillis()
            val liveIds = loadedReplies.filter { it.conversationId == conversationId && it.threadRootId == rootId &&
                !it.isDeleted && (it.expiresAtEpochMs?.let { expiry -> expiry > now } != false) }
                .mapTo(mutableSetOf()) { it.id }
            _state.value = _state.value.copy(loading = false, unavailable = false, error = if (page.cachedOnly) "Offline — showing saved replies" else null, loadedReplyIds = liveIds, offlineJumpId = null, window = page)
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (failure: Exception) {
            val denied = threadAccessDenied((failure as? PulseApiException)?.status)
            val offlineTarget = if (initialJumpMessageId != null && app.pulse.domain.sync.mayUseOfflineThread(failure)) {
                try {
                    threadRepository.cachedThreadTarget(conversationId, rootId, initialJumpMessageId)?.second?.id
                } catch (cancelled: kotlinx.coroutines.CancellationException) {
                    throw cancelled
                } catch (cacheFailure: Exception) {
                    null
                }
            } else null
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            val targetGone = (failure as? PulseApiException)?.code in setOf("message_missing", "message_gone")
            if (denied || targetGone) cancelDocumentOpen()
            _state.value = _state.value.copy(loading = false, error = failure.message, offlineJumpId = offlineTarget,
                loadedReplyIds = if (targetGone) emptySet() else _state.value.loadedReplyIds,
                unavailable = _state.value.unavailable || denied,
                openedFile = if (denied) null else _state.value.openedFile)
        }
    }

    private val readScope by lazy {
        app.pulse.domain.sync.VisibleReadScope(repo, conversationId) {
            conversation.value?.takeIf { it.id == conversationId }?.members?.firstOrNull { it.id == repo.viewerId }
        }
    }
    fun markVisibleRead(messageId: String): app.pulse.domain.sync.VisibleReadIntent =
        readScope.message(messageId)

    fun notify(text: String, isError: Boolean = false) {
        _state.value = _state.value.copy(notice = RoomNotice(text, isError))
    }

    fun consumeNotice() {
        if (_state.value.notice != null) _state.value = _state.value.copy(notice = null)
    }

    private fun currentPoll(message: Message): Message? {
        if (_state.value.unavailable || message.conversationId != conversationId ||
            !threadRootAvailable(parent.value, conversationId, rootId)) return null
        val row = if (message.id == rootId) parent.value else replies.value.firstOrNull { it.id == message.id }
        return row?.takeIf { !it.isDeleted && it.poll?.id == message.poll?.id && it.poll?.closed == false &&
            (it.id == rootId || it.threadRootId == rootId) &&
            (it.expiresAtEpochMs?.let { until -> until > System.currentTimeMillis() } ?: true) }
    }

    fun updatePoll(message: Message, option: String?) {
        val bound = pollRepository ?: return
        val epoch = bound.attachmentSessionKey() ?: return
        val reviewed = currentPoll(message) ?: return
        if (pollJob?.isActive == true || reviewed.poll?.id != reviewed.id) return
        _state.value = _state.value.copy(updatingPollId = reviewed.id)
        pollJob = viewModelScope.launch {
            try {
                if (bound.attachmentSessionKey() != epoch || currentPoll(reviewed) == null) return@launch
                bound.mutateReviewedPoll(reviewed, option).getOrThrow()
                if (bound.attachmentSessionKey() == epoch && option == null && parent.value != null) {
                    notify("Voting closed. Results are final.")
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (failure: Exception) {
                if (bound.attachmentSessionKey() == epoch && parent.value != null) {
                    notify(failure.message ?: "Poll update not confirmed.", isError = true)
                    reloadThread()
                }
            } finally {
                _state.value = _state.value.copy(updatingPollId = null)
            }
        }
    }

    fun cancelPollUpdate() { pollJob?.cancel() }

    suspend fun submitThreadPoll(question: String, options: List<String>): Boolean {
        val bound = pollRepository ?: return false
        val epoch = bound.attachmentSessionKey() ?: return false
        if (_state.value.unavailable || !threadRootAvailable(parent.value, conversationId, rootId)) return false
        return try {
            val queued = bound.createThreadPoll(conversationId, rootId, question, options).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            check(queued.threadRootId == rootId && queued.conversationId == conversationId)
            bound.attachmentSessionKey() == epoch
        } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (failure: Exception) {
            if (bound.attachmentSessionKey() == epoch) notify(failure.message ?: "Could not queue the poll.", isError = true)
            false
        }
    }

    // file download + open/share (same hand-off as the room)


    private fun documentVisible(message: Message): Boolean {
        val current = if (message.id == rootId) parent.value else replies.value.firstOrNull { it.id == message.id }
        return documentRepository?.attachmentSessionKey() != null && conversationId == message.conversationId &&
            !_state.value.unavailable && threadRootAvailable(parent.value, conversationId, rootId) &&
            current != null && current.kind == Message.Kind.FILE && current.conversationId == message.conversationId &&
            current.threadRootId == message.threadRootId && current.filePath == message.filePath &&
            !current.isDeleted && !current.viewOnce &&
            (current.expiresAtRaw == null || current.expiresAtEpochMs?.let { it > System.currentTimeMillis() } == true)
    }

    fun openFile(message: Message, share: Boolean) {
        val bound = documentRepository ?: return
        if (!documentVisible(message) || documentJob?.isActive == true || _state.value.openedFile != null) return
        _state.value = _state.value.copy(downloadingFileId = message.id)
        documentJob = viewModelScope.launch {
            var copy: app.pulse.domain.repository.ChatDocumentCopy? = null
            try {
                val prepared = bound.openChatDocument(message).getOrThrow()
                copy = prepared
                if (!documentVisible(message)) return@launch
                _state.value = _state.value.copy(openedFile = FileReady(prepared, message, share))
                copy = null
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { if (documentVisible(message)) notify("Couldn't download the file", isError = true) }
            finally {
                copy?.discard()
                _state.value = _state.value.copy(downloadingFileId = null)
            }
        }
    }

    suspend fun claimOpenedFile(file: FileReady): Boolean {
        if (_state.value.openedFile != file) return false
        var claimed = false
        try {
            if (!documentVisible(file.message)) return false
            val proof = documentRepository?.confirmChatDocumentHandoff(file.message, file.copy)
            if (_state.value.openedFile != file || !documentVisible(file.message)) return false
            if (proof?.isSuccess != true) {
                notify("Document access could not be confirmed.", isError = true)
                return false
            }
            claimed = true
            return true
        } finally {
            if (_state.value.openedFile == file) _state.value = _state.value.copy(openedFile = null)
            if (!claimed) file.copy.discard()
        }
    }

    fun cancelDocumentOpen() {
        documentJob?.cancel()
        _state.value.openedFile?.copy?.discard()
        _state.value = _state.value.copy(openedFile = null)
    }

    /** Render only after this request receives a one-time grant. */
    suspend fun consumeViewOnce(message: Message, isPresented: () -> Boolean): app.pulse.domain.repository.ViewedOncePhoto? {
        if (message.conversationId != conversationId) return null
        val granted = repo.openReviewedViewOnce(message, isPresented)
            .onFailure { notify(it.message ?: "Couldn't open this photo", isError = true) }.getOrNull()
        return granted?.takeIf { it.isCurrent() && !_state.value.unavailable && threadRootAvailable(parent.value, conversationId, rootId) }
    }

    /** Wave 2 transcript pill (thread parity with the room strip). */
    fun transcribeVoice(messageId: String) {
        if (messageId.startsWith(TEMP_MESSAGE_PREFIX)) return
        viewModelScope.launch {
            repo.transcribeMessage(messageId)
                .onFailure {
                    _state.value = _state.value.copy(
                        notice = RoomNotice("Transcription unavailable", isError = true),
                    )
                }
        }
    }
}

/**
 * ThreadScreen - back header, the parent bubble card, replies (asc, same
 * bubble renderer) and the composer. Opened from the "N replies ↳" chip or
 * "Reply in thread" (route room/{conversationId}/thread/{rootId}).
 */
@Composable
fun ThreadScreen(
    viewerId: String?,
    onBack: () -> Unit,
    viewModel: ThreadViewModel = hiltViewModel(),
    jumpMessageId: String? = viewModel.initialJumpMessageId,
    readingEnabled: Boolean = false, // host must grant foreground/unlocked reading eligibility
) {
    val unreadCount by viewModel.unreadCount.collectAsStateWithLifecycle()
    val firstUnreadMessageId by viewModel.firstUnreadMessageId.collectAsStateWithLifecycle()
    val cachedParent by viewModel.parent.collectAsStateWithLifecycle()
    val cachedReplies by viewModel.replies.collectAsStateWithLifecycle()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val failedReplies by viewModel.failedReplies.collectAsStateWithLifecycle()
    val personalPrivacy by viewModel.personalScreenPrivacy.collectAsStateWithLifecycle()
    val sharedPrivacy by viewModel.sharedScreenPrivacy.collectAsStateWithLifecycle()
    val revealLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current
    val threadPhase by revealLifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val threadSecure = personalPrivacy.on != false || sharedPrivacy != false ||
        !threadPhase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    app.pulse.ui.security.SecureWindowProtection(threadSecure)
    var discardConfirm by remember { mutableStateOf<String?>(null) }
    val revealScope = androidx.compose.runtime.rememberCoroutineScope()
    LaunchedEffect(viewModel, revealLifecycle) {
        revealLifecycle.lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.RESUMED) {
            // A foreground return is a catch-up boundary even when relay state
            // stayed true. Queue a trailing load if another load is still busy.
            viewModel.invalidateScreenPrivacy()
            while (true) {
                viewModel.retry()
                viewModel.refreshScreenPrivacy()
                kotlinx.coroutines.delay(15_000)
            }
        }
    }
    val clipboard = LocalClipboardManager.current
    val clipboardContext = LocalContext.current
    discardConfirm?.let { clientId ->
        // Section 13 item 11 - audited, NOT protected: this AlertDialog shows
        // generic copy only (no message content) inside the thread surface.
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { discardConfirm = null },
            title = { Text("Discard this failed reply?") },
            text = { Text("This removes the saved outgoing reply from this device. Your current draft is kept.") },
            confirmButton = { TextButton(onClick = {
                viewModel.recoverReply(clientId, discard = true)
                discardConfirm = null
            }) { Text("Discard") } },
            dismissButton = { TextButton(onClick = { discardConfirm = null }) { Text("Cancel") } },
        )
    }

    // Do not wait for a separate Room/StateFlow emission to hide refused content.
    val parent = cachedParent.takeUnless { state.unavailable }
    val replies = if (state.unavailable) emptyList() else cachedReplies
    // R3-B item 2 - the roster that drives @mention highlight in bubbles.
    val conversation by viewModel.conversation.collectAsStateWithLifecycle()
    val memberNames = conversation?.memberNames.orEmpty()

    val context = LocalContext.current
    val haptics = app.pulse.ui.rememberGatedHaptics()
    val listState = rememberLazyListState()
    val snackbar = remember { SnackbarHostState() }

    val draft = state.draft
    var lightboxTarget by remember { mutableStateOf<Message?>(null) }
    var oncePhoto by remember { mutableStateOf<app.pulse.domain.repository.ViewedOncePhoto?>(null) }
    LaunchedEffect(lightboxTarget?.id) {
        if (oncePhoto?.message?.id != lightboxTarget?.id) oncePhoto = null
    }
    val motionPhase by revealLifecycle.lifecycle.currentStateFlow.collectAsStateWithLifecycle()
    val motionFocused = androidx.compose.ui.platform.LocalWindowInfo.current.isWindowFocused
    val confirmationScope = if(readingEnabled && !state.unavailable && lightboxTarget==null &&
        discardConfirm==null && motionFocused && motionPhase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) &&
        viewerId!=null && parent!=null) "$viewerId|${parent.id}" else null
    val pollAllowed = readingEnabled && !state.unavailable && lightboxTarget == null && discardConfirm == null &&
        motionPhase.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED) && viewerId != null && parent != null
    var closePollCandidate by remember(viewModel.rootId) { mutableStateOf<Message?>(null) }
    var threadPollComposer by remember(viewModel.rootId) { mutableStateOf(false) }
    if (threadPollComposer) {
        PollBuilderSheet(onDismiss = { threadPollComposer = false }, onCreate = { question, options ->
            pollAllowed && viewModel.submitThreadPoll(question, options)
        })
    }
    LaunchedEffect(pollAllowed) {
        if (!pollAllowed) {
            closePollCandidate = null
            viewModel.cancelPollUpdate()
        }
    }
    closePollCandidate?.takeIf { pollAllowed }?.let { target ->
        AlertDialog(
            onDismissRequest = { closePollCandidate = null },
            title = { Text("End this poll?") },
            text = { Text("No one will be able to vote after it closes.") },
            confirmButton = { TextButton(onClick = {
                closePollCandidate = null
                if (pollAllowed) viewModel.updatePoll(target, null)
            }) { Text("End poll") } },
            dismissButton = { TextButton(onClick = { closePollCandidate = null }) { Text("Cancel") } },
        )
    }
    var openingViewOnce by remember(viewModel.rootId) { mutableStateOf(false) }
    val oncePresentation = rememberViewOncePresentation(viewModel.rootId to viewerId,
        readingEnabled && parent != null && !state.unavailable && discardConfirm == null)
    fun openViewOnce(target: Message) {
        val stillPresented = oncePresentation.capture()
        if (!stillPresented() || openingViewOnce || lightboxTarget != null) return
        openingViewOnce = true
        revealScope.launch {
            try {
                viewModel.consumeViewOnce(target, stillPresented)?.let {
                    if (it.isCurrent() && revealLifecycle.lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
                        oncePhoto = it; lightboxTarget = it.message
                    }
                }
            } finally { openingViewOnce = false }
        }
    }
    ThreadReadReceipts(
        ownerKey = viewModel,
        enabled = readingEnabled && !state.unavailable && lightboxTarget == null && discardConfirm == null,
        connected = state.connected == true,
        root = parent,
        replies = replies,
        listState = listState,
        onRead = viewModel::markVisibleRead,
    )
    var anchoredToLatest by remember(viewModel.rootId) { mutableStateOf(false) }
    var jumpResolved by remember(viewModel.rootId, jumpMessageId) { mutableStateOf(false) }
    var flashId by remember(viewModel.rootId, jumpMessageId) { mutableStateOf<String?>(null) }
    val latestThread by rememberUpdatedState(parent to replies)

    // Navigation carries the reply ID all the way into the rendered thread.
    // Wait for Room -> Compose propagation, not merely the HTTP response.
    LaunchedEffect(jumpMessageId, jumpResolved, state.loadedReplyIds, state.offlineJumpId, state.unavailable, state.loading) {
        val target = jumpMessageId ?: return@LaunchedEffect
        val offline = state.offlineJumpId
        val confirmed = if (offline != null) {
            // Cache absence says nothing about any OTHER target. Never turn
            // this one-row fallback into a false "reply deleted" result.
            if (offline != target) return@LaunchedEffect
            setOf(target)
        } else state.loadedReplyIds ?: return@LaunchedEffect
        if (jumpResolved || state.unavailable || state.loading) return@LaunchedEffect
        anchoredToLatest = true
        if (target !in confirmed) {
            viewModel.notify("That reply is no longer available in this thread.", isError = true)
            jumpResolved = true
            return@LaunchedEffect
        }
        val rendered = kotlinx.coroutines.withTimeoutOrNull(3_000) {
            androidx.compose.runtime.snapshotFlow {
                val (root, rows) = latestThread
                root?.let { app.pulse.domain.sync.threadReplyTargetIndex(rows, it, target) }
            }.first { it != null }
        }
        if (rendered != null) {
            androidx.compose.runtime.withFrameNanos { }
            val (root, rows) = latestThread
            val index = root?.let { app.pulse.domain.sync.threadReplyTargetIndex(rows, it, target) }
            if (index != null) {
                listState.scrollToItem(index + 1) // parent header is item zero
                flashId = target
            } else viewModel.notify("That reply is no longer available.", isError = true)
        } else viewModel.notify("Couldn't display that reply. Try opening it again.", isError = true)
        jumpResolved = true
    }
    LaunchedEffect(flashId) {
        if (flashId != null) { kotlinx.coroutines.delay(1_700); flashId = null }
    }

    LaunchedEffect(parent, replies, lightboxTarget?.id) {
        val target = lightboxTarget
        if (target != null && (parent == null || parent?.isDeleted == true ||
                (parent?.id != target.id && replies.none { it.id == target.id && !it.isDeleted }))) {
            lightboxTarget = null
        }
    }

    val viewportReplies = androidx.compose.runtime.rememberUpdatedState(replies)
    LaunchedEffect(viewModel, listState) {
        androidx.compose.runtime.snapshotFlow {
            val rows = viewportReplies.value
            val visible = listState.layoutInfo.visibleItemsInfo
            val first = visible.firstOrNull { item -> rows.any { it.id == item.key } }?.key as? String
            first to visible.any { it.key == rows.lastOrNull()?.id }
        }.collect { (first, tail) -> viewModel.viewport(first, tail) }
    }
    // Stick to the newest reply as the thread grows (realtime appends);
    // the first non-empty emission jumps straight to the end.
    LaunchedEffect(replies.lastOrNull()?.id) {
        if (replies.isEmpty() || (jumpMessageId != null && !jumpResolved)) return@LaunchedEffect
        val lastVisible = listState.layoutInfo.visibleItemsInfo.lastOrNull()?.index ?: -1
        val nearBottom = lastVisible >= replies.size - 1
        if (state.window?.hasNewer != true && (!anchoredToLatest || nearBottom)) {
            listState.scrollToItem(replies.size) // include the parent header
            anchoredToLatest = true
        }
    }

    LaunchedEffect(state.notice) {
        val notice = state.notice ?: return@LaunchedEffect
        snackbar.showSnackbar(notice.text, withDismissAction = false)
        viewModel.consumeNotice()
    }

    val documentLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    DisposableEffect(viewModel, documentLifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) viewModel.cancelDocumentOpen()
        }
        documentLifecycle.addObserver(observer)
        onDispose { documentLifecycle.removeObserver(observer); viewModel.cancelDocumentOpen(); viewModel.cancelPollUpdate() }
    }
    LaunchedEffect(state.openedFile) {
        val file = state.openedFile ?: return@LaunchedEffect
        if (!documentLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
            viewModel.cancelDocumentOpen(); return@LaunchedEffect
        }
        if (!viewModel.claimOpenedFile(file)) return@LaunchedEffect
        if (!documentLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)) {
            file.copy.discard(); return@LaunchedEffect
        }
        runCatching {
            val intent = if (file.share) {
                MediaSupport.buildShareIntent(context, file.path, file.mime, null)
            } else {
                MediaSupport.buildOpenIntent(context, file.path, file.mime)
            }
            context.startActivity(intent)
        }.onFailure { file.copy.discard() }
    }

    Column(
        Modifier
            .fillMaxSize()
            .statusBarsPadding()
            .navigationBarsPadding()
            .imePadding(),
    ) {
        Surface(tonalElevation = 2.dp, color = MaterialTheme.colorScheme.surface.copy(alpha = 0.94f)) {
            Row(
                Modifier.fillMaxWidth().padding(horizontal = 6.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                IconButton(onClick = onBack) {
                    Icon(PulseIcons.ChevronLeft, contentDescription = "Back")
                }
                Icon(PulseIcons.ChatBubble, contentDescription = null, tint = PulsePalette.Emerald, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(10.dp))
                Column(Modifier.weight(1f)) {
                    Text(
                        unreadCount?.takeIf { it > 0 }?.let { "Thread · $it unread" } ?: "Thread",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.SemiBold,
                    )
                    Text(
                        // Section-5 anonymity audit: the thread header uses the
                        // masked attribution, never the raw account name.
                        parent?.displayAuthorName?.let { "Replies to $it" } ?: "…",
                        style = MaterialTheme.typography.labelMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
            }
        }

        state.window?.let { window ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                TextButton(enabled = window.hasOlder && !state.loading, onClick = { viewModel.pageReplies(true) }) { Text("Earlier replies") }
                TextButton(enabled = window.hasNewer && !state.loading, onClick = { viewModel.pageReplies(false) }) { Text("Later replies") }
            }
        }
        Box(Modifier.weight(1f)) {
            LazyColumn(
                state = listState,
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                if (parent != null) item(key = "thread-root-heading") {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                Icon(
                                    PulseIcons.ChatBubble,
                                    contentDescription = "Thread root",
                                    tint = PulsePalette.Emerald,
                                    modifier = Modifier.size(12.dp),
                                )
                                Text(
                                    "Thread root",
                                    style = MaterialTheme.typography.labelSmall,
                                    color = PulsePalette.Emerald,
                                    fontWeight = FontWeight.SemiBold,
                                )
                            }
                            Spacer(Modifier.width(4.dp))
                }
                if (pollAllowed) item(key = "new-thread-poll") {
                    TextButton(onClick = { threadPollComposer = true }) { Text("New poll in this thread") }
                }
                item(key = "thread-parent") {
                    parent?.let { root ->
                        Column(
                            Modifier
                                .fillMaxWidth()
                                .background(
                                    MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.35f),
                                    RoundedCornerShape(16.dp),
                                )
                                .padding(10.dp),
                            horizontalAlignment = if (root.authorId == viewerId) Alignment.End else Alignment.Start,
                        ) {
                            ThreadContentBubble(
                                message = root,
                                privateConversationId = conversation?.takeIf { it.kind == Conversation.Kind.DM }?.id,
                                confirmationScope = confirmationScope,
                                viewerId = viewerId,
                                downloading = false,

                                voicePlayer = viewModel.voicePlayer,
                                memberNames = memberNames,
                                onConsumeViewOnce = { target ->
                                    openViewOnce(target)
                                },
                                onTranscribe = viewModel::transcribeVoice,
                                onOpenImage = { lightboxTarget = root },
                                onOpenFile = { viewModel.openFile(root, share = false) },
                                onPollVote = if (pollAllowed && state.updatingPollId == null)
                                    { option -> viewModel.updatePoll(root, option) } else null,
                                onPollClose = if (pollAllowed && state.updatingPollId == null && root.authorId == viewerId)
                                    ({ closePollCandidate = root }) else null,
                            )
                        }
                    }
                }
                replies.forEach { reply ->
                    if (reply.id == firstUnreadMessageId) item(key = "thread-unread-divider") { UnreadDivider() }
                    item(key = reply.id) {
                    Column(
                        Modifier.fillMaxWidth().then(if (flashId == reply.id)
                            Modifier.border(2.dp, PulsePalette.Amber, RoundedCornerShape(16.dp)) else Modifier),
                        horizontalAlignment = if (reply.authorId == viewerId) Alignment.End else Alignment.Start,
                    ) {
                        ThreadContentBubble(
                            message = reply,
                            privateConversationId = conversation?.takeIf { it.kind == Conversation.Kind.DM }?.id,
                            confirmationScope = confirmationScope,
                            viewerId = viewerId,
                            downloading = state.downloadingFileId == reply.id,

                            voicePlayer = viewModel.voicePlayer,
                            memberNames = memberNames,
                            onConsumeViewOnce = { target ->
                                openViewOnce(target)
                            },
                            onTranscribe = viewModel::transcribeVoice,
                            onOpenImage = { lightboxTarget = reply },
                            onOpenFile = { viewModel.openFile(reply, share = false) },
                                onPollVote = if (pollAllowed && state.updatingPollId == null)
                                    { option -> viewModel.updatePoll(reply, option) } else null,
                                onPollClose = if (pollAllowed && state.updatingPollId == null && reply.authorId == viewerId)
                                    ({ closePollCandidate = reply }) else null,
                        )
                    }
                }
                }
                items(failedReplies, key = { "failed-" + it.clientId }) { entry ->
                    Column(Modifier.fillMaxWidth().padding(10.dp)) {
                        Text("Not sent · saved on this device", style = MaterialTheme.typography.labelMedium)
                        Text(entry.content.ifBlank { "Saved attachment" }, style = MaterialTheme.typography.bodySmall, maxLines = 3)
                        Text(entry.failureReason.orEmpty(), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                        Row {
                            TextButton(onClick = { viewModel.recoverReply(entry.clientId, discard = false) },
                                enabled = !state.unavailable && threadRootAvailable(parent, viewModel.conversationId, viewModel.rootId)) { Text("Retry original") }
                            TextButton(enabled = entry.content.isNotEmpty(), onClick = { SensitiveClipboard.copy(clipboardContext, "failed reply", entry.content) }) { Text("Copy") }
                            TextButton(onClick = { discardConfirm = entry.clientId }) { Text("Discard") }
                        }
                    }
                }
            }

            androidx.compose.animation.AnimatedVisibility(
                visible = state.error != null,
                enter = fadeIn() + scaleIn(initialScale = 0.9f, animationSpec = PulseMotion.soft()),
                exit = fadeOut() + scaleOut(targetScale = 0.9f),
                modifier = Modifier.align(Alignment.BottomCenter).padding(16.dp),
            ) {
                Surface(
                    shape = RoundedCornerShape(14.dp),
                    color = MaterialTheme.colorScheme.errorContainer,
                ) {
                    Row(Modifier.padding(horizontal = 14.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text(state.error ?: "", color = MaterialTheme.colorScheme.onErrorContainer, style = MaterialTheme.typography.bodySmall)
                        Spacer(Modifier.width(10.dp))
                        TextButton(onClick = viewModel::retry) { Text("Retry") }
                    }
                }
            }

            // Durable replies survive the connection dropping.
            androidx.compose.animation.AnimatedVisibility(visible = state.connected == false && !state.unavailable && parent != null) {
                Surface(
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.85f),
                    modifier = Modifier.align(Alignment.TopCenter).fillMaxWidth(),
                ) {
                    Text(
                        "Offline — replies are saved and sent when connected",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(horizontal = 14.dp, vertical = 6.dp),
                    )
                }
            }
        }

        if (!state.loading && (parent == null || parent?.isDeleted == true)) {
            Text("This thread is unavailable. Your draft is kept.", modifier = Modifier.padding(12.dp), style = MaterialTheme.typography.bodySmall)
        }
        // Composer - thread reply send (parentId rides the ordinary path).
        Surface(tonalElevation = 2.dp, color = MaterialTheme.colorScheme.surface.copy(alpha = 0.94f)) {
            val canSend = draft.isNotBlank() && !state.sending && !state.unavailable && threadRootAvailable(parent, viewModel.conversationId, viewModel.rootId)
            AdaptiveChatInputRow(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 8.dp),
                leading = {
                    ThreadAttachmentControl(viewModel.threadAttachmentRepository, viewModel.conversationId, viewModel.rootId,
                        valid = !state.unavailable && threadRootAvailable(parent, viewModel.conversationId, viewModel.rootId),
                        active = readingEnabled && lightboxTarget == null && discardConfirm == null && !threadPollComposer)
                },
                editor = {
                    BasicTextField(
                        value = draft,
                        onValueChange = viewModel::changeDraft,
                        textStyle = MaterialTheme.typography.bodyLarge.copy(color = MaterialTheme.colorScheme.onSurface, lineHeight = 29.sp, lineHeightStyle = androidx.compose.ui.text.style.LineHeightStyle(androidx.compose.ui.text.style.LineHeightStyle.Alignment.Center, androidx.compose.ui.text.style.LineHeightStyle.Trim.None)),
                        cursorBrush = SolidColor(PulsePalette.Emerald),
                        modifier = Modifier
                            .fillMaxWidth()
                            .semantics { contentDescription = "Reply" }
                            .background(MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.6f), RoundedCornerShape(22.dp))
                            .padding(horizontal = 16.dp, vertical = 11.dp),
                        maxLines = 5,
                        decorationBox = { inner ->
                            Box {
                                if (draft.isEmpty()) {
                                    Text("Reply in thread", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyLarge)
                                }
                                inner()
                            }
                        },
                    )
                },
                trailing = {
                    IconButton(
                        enabled = canSend,
                        onClick = {
                            if (!canSend) return@IconButton
                            viewModel.send()
                            jumpResolved = true // an explicit send supersedes a suspended search jump
                            anchoredToLatest = false
                            flashId = null
                            haptics.performHapticFeedback(HapticFeedbackType.TextHandleMove)
                        },
                        modifier = Modifier
                            .clip(CircleShape)
                            .size(48.dp)
                            .background(
                                if (canSend) {
                                    Brush.linearGradient(listOf(PulsePalette.Emerald, PulsePalette.EmeraldDeep))
                                } else {
                                    SolidColor(MaterialTheme.colorScheme.surfaceVariant)
                                },
                                CircleShape,
                            ),
                    ) {
                        Icon(
                            PulseIcons.PaperPlane,
                            contentDescription = "Send reply",
                            tint = if (canSend) Color.White else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(20.dp),
                        )
                    }
                },
            )
        }

        SnackbarHost(hostState = snackbar)
    }

    lightboxTarget?.let { target ->
        ImageLightbox(message = target, secure = threadSecure, oncePhoto = oncePhoto, onDismiss = {
            lightboxTarget = null; oncePhoto = null
        })
    }
}

/** One thread row - same renderer family as the river (tombstone/media/text). */
@Composable
private fun ThreadContentBubble(
    message: Message,
    privateConversationId: String?,
    confirmationScope: String?,
    viewerId: String?,
    downloading: Boolean,
    voicePlayer: VoicePlayer,
    memberNames: List<String> = emptyList(),
    onConsumeViewOnce: (Message) -> Unit,
    onTranscribe: (String) -> Unit,
    onOpenImage: () -> Unit,
    onOpenFile: () -> Unit,
    onPollVote: ((String) -> Unit)? = null,
    onPollClose: (() -> Unit)? = null,
) {
    val mine = message.authorId == viewerId
    val tombstoneInk=app.pulse.ui.rememberRoomConfirmationMotion(message.id,message.isDeleted,confirmationScope)
    if (!message.isDeleted) message.unavailableInteraction()?.let {
        Text(it, style = MaterialTheme.typography.bodySmall)
        return
    }
    message.integrationLabel?.let { origin ->
        Text(origin, style = MaterialTheme.typography.labelSmall, color = PulsePalette.Emerald, fontWeight = FontWeight.SemiBold)
    }
    // Wave 2 view-once gating - same state machine as the room river.
    val viewOncePhoto = message.viewOnce && message.imagePath != null
    val burned = viewOncePhoto && !mine && message.viewedAt != null
    val gated = viewOncePhoto && !mine && message.viewedAt == null && !message.isDeleted
    when {
        message.isDeleted -> TombstoneBubble(Modifier.roomConfirmationInk(tombstoneInk, tombstone = true))
        viewOncePhoto && mine && message.imagePath == "/api/messages/${message.id}/view-once" ->
            Text(if (message.viewedAt == null) "View-once photo sent" else "Photo opened")
        message.poll != null || message.kind == Message.Kind.POLL -> PollCard(
            message = message,
            viewerId = viewerId,
            mine = mine,
            onVote = onPollVote?.let { callback -> { _, option -> callback(option) } },
            onClose = onPollClose?.let { callback -> { _ -> callback() } },
        )
        burned -> BurnedPhotoBubble()
        gated -> ViewOnceGateBubble(
            imagePath = message.imagePath,
            mine = mine,
            onOpen = { onConsumeViewOnce(message) },
        )
        message.imagePath != null -> ImageBubble(message = message, mine = mine, onOpen = onOpenImage)
        // R1-W2F F-MD-07 - pins render the same tappable row in threads
        // (threads reply on any row kind; the room render lives in the river).
        message.kind == Message.Kind.LOCATION -> LocationPinBubble(message = message, mine = mine)
        message.filePath != null || message.kind == Message.Kind.FILE -> FileBubble(
            message = message,
            mine = mine,
            downloading = downloading,
            onOpen = onOpenFile,
        )
        else -> Bubble(
            message = message,
            privateConversationId = privateConversationId,
            mine = mine,
            flashing = false,
            onLongPress = null,
            onQuoteClick = null,
            voicePlayer = voicePlayer,
            onTranscribe = onTranscribe,
            // R3-B item 2 - mentions highlight inside threads too.
            memberNames = memberNames,
            modifier = Modifier.widthIn(max = 300.dp),
        )
    }
}
