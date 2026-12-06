package app.pulse.feature.chat

import app.pulse.ui.PulseIcons
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import app.pulse.domain.sync.RoomControlGate
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import app.pulse.domain.model.Automation
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.ConvTheme
import app.pulse.domain.model.ConversationMember
import app.pulse.domain.model.GroupMeta
import app.pulse.domain.model.User
import app.pulse.domain.model.Webhook
import app.pulse.domain.repository.PulseRepository
import app.pulse.ui.PulseAvatar
import coil.compose.AsyncImage
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

/**
 * Group info - the native rebuild of web group-info-sheet.tsx / room-info-page.tsx
 * (REM-A P1): members with role chips, admin-only add/promote/demote/kick,
 * rename + announcement mode, the disappearing-TTL picker (F-MS-19), slow mode,
 * the admin-only invite create/regenerate + copy (pulse://invite/<code>) and
 * Leave group with confirm (last-admin succession is server-side).
 */
@HiltViewModel
class GroupInfoViewModel @Inject constructor(
    savedStateHandle: androidx.lifecycle.SavedStateHandle,
    // R2-A item 9 - the photo pick's data-URL conversion needs the app context.
    @dagger.hilt.android.qualifiers.ApplicationContext private val appContext: android.content.Context,
    private val repo: PulseRepository,
) : ViewModel() {

    val conversationId: String = savedStateHandle.get<String>("conversationId").orEmpty()

    /** THIS viewer (prefs-sourced) - drives the (you) tag + self-row guard. */
    val viewerId: String? get() = repo.viewerId
    val personalScreenPrivacy = repo.observePersonalScreenPrivacy(conversationId)
        .stateIn(viewModelScope, SharingStarted.Eagerly, app.pulse.domain.model.PersonalScreenPrivacy())

    data class UiState(
        val loading: Boolean = false,
        val ttlPending: Boolean = false,
        /** Live server meta (roles/TTL/broadcast/slow mode/invite). */
        val meta: GroupMeta? = null,
        /** Roster picker rows (directory minus existing members). */
        val directory: List<User> = emptyList(),
        val notice: String? = null,
        val noticeError: Boolean = false,
        /** Set once THIS viewer successfully left - the screen pops. */
        val left: Boolean = false,
    )

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    val conversation: StateFlow<Conversation?> = repo.observeConversations()
        .map { list -> list.firstOrNull { it.id == conversationId } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    private var metaReadTicket = 0L
    private var metaReviewEpoch: String? = null

    fun load() {
        if (_state.value.ttlPending) return
        val ticket = ++metaReadTicket
        val owner = repo.viewerId
        val epoch = repo.attachmentSessionKey()
        _state.value = _state.value.copy(loading = true)
        viewModelScope.launch {
            val meta = repo.groupMeta(conversationId).getOrNull()
            if (metaReadTicket == ticket && repo.viewerId == owner && repo.attachmentSessionKey() == epoch) {
                metaReviewEpoch = epoch.takeIf { meta != null }
                _state.value = _state.value.copy(loading = false, meta = meta)
            }
        }
    }

    private fun notify(text: String, isError: Boolean = false) {
        _state.value = _state.value.copy(notice = text, noticeError = isError)
    }

    fun consumeNotice() {
        if (_state.value.notice != null) {
            _state.value = _state.value.copy(notice = null, noticeError = false)
        }
    }

    private val _groupSettingBusy = MutableStateFlow(false)
    val groupSettingBusy: StateFlow<Boolean> = _groupSettingBusy.asStateFlow()

    fun rename(previous: String, name: String) = saveGroupSetting("Group renamed") { signed ->
        if (conversationId.startsWith("g_")) signed.reviewedGroupRename(conversationId, previous, name)
        else signed.renameGroup(conversationId, name)
    }

    fun setBroadcast(previous: Boolean, on: Boolean) =
        saveGroupSetting(if (on) "Announcement mode on. Only admins can post." else "Announcement mode off.") { signed ->
            if (conversationId.startsWith("g_")) signed.reviewedGroupAnnouncement(conversationId, previous, on)
            else signed.setGroupBroadcast(conversationId, on)
        }

    private fun saveGroupSetting(success: String, write: suspend (PulseRepository) -> Result<Unit>) {
        val target = (if (conversationId.startsWith("g_")) repo.boundReviewedGroupMembers() else repo.boundToCurrentAccount()) ?: return
        val epoch = target.attachmentSessionKey() ?: return
        fun owns() = repo.attachmentSessionKey() == epoch && target.attachmentSessionKey() == epoch
        if (_groupSettingBusy.value || !owns() || metaReviewEpoch != epoch || _state.value.meta?.isAdmin != true) return
        _groupSettingBusy.value = true
        viewModelScope.launch {
            try {
                if (!owns()) return@launch
                write(target).getOrThrow()
                if (owns()) { notify(success); load() }
            } catch (cancelled: CancellationException) { throw cancelled } catch (failure: Exception) {
                if (owns()) {
                    notify(failure.message ?: "The change was not confirmed. Review the current group settings.", isError = true)
                    load()
                }
            } finally { _groupSettingBusy.value = false }
        }
    }

    /** F-MS-19 - server presets 0 · 86 400 · 604 800 · 2 592 000 (route truth). */
    fun setTtl(ttlSeconds: Int, reviewed: GroupMeta) {
        if (_state.value.ttlPending || reviewed.ttlSeconds == ttlSeconds || _state.value.meta != reviewed) return
        val timer = reviewed.roomTimerReview ?: return
        metaReadTicket++
        _state.value = _state.value.copy(ttlPending = true, loading = false)
        val owner = repo.viewerId
        val epoch = repo.attachmentSessionKey()
        viewModelScope.launch {
            try {
                repo.setDisappearingTtl(conversationId, ttlSeconds, timer)
                    .onSuccess { applied ->
                        if (repo.viewerId == owner && repo.attachmentSessionKey() == epoch) {
                            _state.value = _state.value.copy(meta = _state.value.meta?.copy(
                                ttlSeconds = applied.seconds, ttlRevision = applied.revision, roomTimerReview = applied))
                            notify(if (applied.seconds > 0) "New messages disappear (${ttlLabel(applied.seconds)})" else "Disappearing messages off")
                        }
                    }
                    .onFailure {
                        if (repo.viewerId == owner && repo.attachmentSessionKey() == epoch) {
                            _state.value = _state.value.copy(meta = null)
                            notify(it.message ?: "Couldn't update disappearing messages. Review the current timer.", isError = true)
                        }
                    }
            } finally {
                _state.value = _state.value.copy(ttlPending = false)
            }
            if (repo.viewerId == owner && repo.attachmentSessionKey() == epoch) load()
        }
    }

    /** R44 slow mode - admin-only; presets 0/5/10/30/60/300. */
    fun setSlowMode(seconds: Int, reviewed: Int) {
        val epoch = repo.attachmentSessionKey() ?: return
        viewModelScope.launch {
            if (repo.attachmentSessionKey() != epoch) return@launch
            val result = repo.setSlowMode(conversationId, seconds, reviewed)
            if (repo.attachmentSessionKey() != epoch) return@launch
            result.onSuccess {
                notify(if (it > 0) "Slow mode: one message every ${slowLabel(it)}" else "Slow mode off")
            }.onFailure { notify(it.message ?: "Couldn't update slow mode", isError = true) }
            load()
        }
    }

    fun addMembers(userIds: List<String>) {
        val signed = repo.boundReviewedGroupMembers() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        val selected = userIds.toList()
        viewModelScope.launch {
            if (repo.attachmentSessionKey() != epoch) return@launch
            signed.addGroupMembers(conversationId, selected)
                .also { if (repo.attachmentSessionKey() != epoch || signed.attachmentSessionKey() != epoch) return@launch }
                .onSuccess { added ->
                    notify(if (added.isEmpty()) "They're already in the group" else "Added ${added.size} ${if (added.size == 1) "member" else "members"}")
                    load()
                }
                .onFailure { notify(it.message ?: "Couldn't add members", isError = true) }
        }
    }

    private val _memberChangeBusy = MutableStateFlow(false)
    val memberChangeBusy: StateFlow<Boolean> = _memberChangeBusy.asStateFlow()

    fun setRole(member: ConversationMember, promote: Boolean) =
        changeMember(member, if (promote) "admin" else "member")

    fun kick(member: ConversationMember) = changeMember(member, null)

    private fun changeMember(member: ConversationMember, next: String?) {
        val native = conversationId.startsWith("g_")
        val previous = member.role
        val signed = (if (native) repo.boundReviewedGroupMembers() else repo.boundToCurrentAccount()) ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        fun owns() = repo.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch
        if (_memberChangeBusy.value || _state.value.meta?.isAdmin != true || metaReviewEpoch != epoch || !owns()) return
        _memberChangeBusy.value = true
        viewModelScope.launch {
            try {
                if (!owns()) return@launch
                if (native) {
                    signed.reviewedGroupMemberChange(conversationId, member.id,
                        requireNotNull(previous) { "Review this member's current role." }, next).getOrThrow()
                } else if (next == null) signed.kickMember(conversationId, member.id).getOrThrow()
                else signed.setMemberRole(conversationId, member.id, next == "admin").getOrThrow()
                if (owns()) {
                    notify(when (next) { "admin" -> "Promoted to admin"; "member" -> "Demoted to member"; else -> "Removed from the group" })
                    load()
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                if (owns()) {
                    notify(failure.message ?: "The member change wasn't confirmed. Review the current roster.", isError = true)
                    load()
                }
            } finally { _memberChangeBusy.value = false }
        }
    }

    private val _inviteBusy = MutableStateFlow(false)
    val inviteBusy: StateFlow<Boolean> = _inviteBusy.asStateFlow()

    fun createInvite(regenerate: Boolean) {
        val reviewed = _state.value.meta?.inviteCode
        runInviteChange { signed ->
            val next = signed.createReviewedGroupInvite(conversationId, regenerate, reviewed).getOrThrow()
            next to (if (regenerate) "Invite link replaced. The old link no longer works." else "Invite link ready.")
        }
    }

    fun revokeInvite(reviewed: String) {
        if (_state.value.meta?.inviteCode != reviewed) return
        runInviteChange { signed ->
            signed.revokeReviewedGroupInvite(conversationId, reviewed).getOrThrow()
            null to "Invite link disabled."
        }
    }

    private fun runInviteChange(action: suspend (PulseRepository) -> Pair<String?, String>) {
        val signed = repo.boundGroupInvites() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        if (_inviteBusy.value || _state.value.meta?.isAdmin != true || metaReviewEpoch != epoch) return
        _inviteBusy.value = true
        viewModelScope.launch {
            try {
                if (repo.attachmentSessionKey() != epoch) return@launch
                val (next, message) = action(signed)
                if (repo.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch) {
                    _state.value = _state.value.copy(meta = _state.value.meta?.copy(inviteCode = next))
                    notify(message); load()
                }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                if (repo.attachmentSessionKey() == epoch && signed.attachmentSessionKey() == epoch) {
                    _state.value = _state.value.copy(meta = _state.value.meta?.copy(inviteCode = null))
                    notify(failure.message ?: "The link change was not confirmed.", isError = true)
                    load()
                }
            } finally { _inviteBusy.value = false }
        }
    }

    fun leave() {
        val signed = repo.boundReviewedGroupMembers() ?: return
        val epoch = signed.attachmentSessionKey() ?: return
        viewModelScope.launch {
            if (repo.attachmentSessionKey() != epoch) return@launch
            signed.leaveGroup(conversationId)
                .also { if (repo.attachmentSessionKey() != epoch || signed.attachmentSessionKey() != epoch) return@launch }
                .onSuccess { outcome ->
                    _state.value = _state.value.copy(left = true)
                    if (outcome.promotedUserId != null) {
                        notify("You left - a new admin was promoted")
                    }
                }
                .onFailure { notify(it.message ?: "Couldn't leave the group", isError = true) }
        }
    }

    // R2-C item 1 - DM adaptations: conv theme + mute

    /**
     * Per-conversation themes for the DM "Chat theme" entry (the same
     * F-FX-05 store the room header's sheet writes; LRU-capped at 48).
     */
    val convThemes: StateFlow<Map<String, ConvTheme>> = repo.convThemes
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyMap())

    /** The Appearance global wallpaper - the ConvThemeSheet fallback line. */
    val globalWallpaper: StateFlow<String> = repo.pulsePrefs
        .map { it.wallpaper ?: "none" }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), "none")

    suspend fun reviewConvTheme() = repo.refreshConvTheme(conversationId)

    suspend fun applyReviewedConvTheme(next: ConvTheme?, reviewed: app.pulse.domain.model.ConvThemeReview) =
        repo.setReviewedConvTheme(conversationId, next, reviewed)

    suspend fun retryConvTheme(reviewed: app.pulse.domain.model.ConvThemeReview) = repo.retryReviewedConvTheme(reviewed)

    /**
     * R2-C item 1 - the room-info mute row (web room-info-page.tsx:858-901
     * muteMutation parity): presets 8h · 1w · always, null = unmute.
     */
    fun setMute(until: String?) {
        viewModelScope.launch {
            repo.setMutedUntil(conversationId, until)
                .onSuccess {
                    notify(if (until == null) "Notifications unmuted" else "Notifications muted")
                }
                .onFailure { notify(it.message ?: "Couldn't update notifications", isError = true) }
        }
    }

    fun loadDirectory() {
        viewModelScope.launch {
            val users = runCatching { repo.users().getOrDefault(emptyList()) }.getOrDefault(emptyList())
            val existing = conversation.value?.memberIds?.toSet() ?: emptySet()
            _state.value = _state.value.copy(directory = users.filter { it.id !in existing && it.id != repo.viewerId })
        }
    }

    // R2-A item 6 - AUTOMATIONS (web automations-sheet.tsx)

    data class AutomationsUi(
        val rows: List<Automation> = emptyList(),
        val loading: Boolean = false,
        val loadError: String? = null,
        val creating: Boolean = false,
        /** id → busy row (toggle/rename/delete in flight). */
        val busyIds: Set<String> = emptySet(),
    )

    private val _automations = MutableStateFlow(AutomationsUi())
    val automations: StateFlow<AutomationsUi> = _automations.asStateFlow()

    private val automationGate = RoomControlGate { repo.attachmentSessionKey() }
    private var automationSnapshotOwner: String? = null

    fun loadAutomations() {
        val ticket = automationGate.beginRead() ?: return
        if (automationSnapshotOwner != ticket.owner) _automations.value = AutomationsUi()
        _automations.value = _automations.value.copy(loading = true, loadError = null, creating = false, busyIds = emptySet())
        viewModelScope.launch {
            try {
                if (!automationGate.isCurrent(ticket)) return@launch
                val rows = repo.automations(conversationId).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (automationGate.isCurrent(ticket)) {
                    automationSnapshotOwner = ticket.owner
                    _automations.value = _automations.value.copy(rows = rows)
                }
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (automationGate.isCurrent(ticket)) _automations.value = _automations.value.copy(rows = emptyList(), loadError = error.message ?: "Could not load automations. Try again.")
            } finally {
                if (automationGate.isCurrent(ticket)) _automations.value = _automations.value.copy(loading = false)
            }
        }
    }

    private fun changeAutomation(id: String? = null, deleting: Boolean = false, confirmed: () -> Unit = {},
                                 notice: String, operation: suspend () -> Automation?) {
        if (_automations.value.loading || _automations.value.loadError != null) return
        if (automationSnapshotOwner != repo.attachmentSessionKey()) { loadAutomations(); return }
        val ticket = automationGate.beginWrite() ?: return
        _automations.value = _automations.value.copy(creating = id == null, busyIds = id?.let { setOf(it) } ?: emptySet(), loading = false)
        viewModelScope.launch {
            try {
                if (!automationGate.isCurrent(ticket)) return@launch
                val row = operation()
                currentCoroutineContext().ensureActive()
                if (!automationGate.isCurrent(ticket)) return@launch
                val rows = _automations.value.rows
                _automations.value = _automations.value.copy(rows = when {
                    deleting -> rows.filterNot { it.id == id }
                    row != null -> if (rows.any { it.id == row.id }) rows.map { if (it.id == row.id) row else it } else rows + row
                    else -> rows
                })
                confirmed()
                notify(notice)
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (automationGate.isCurrent(ticket)) notify(error.message ?: "Could not change the automation", isError = true)
            } finally {
                if (automationGate.finishWrite(ticket)) {
                    _automations.value = if (repo.attachmentSessionKey() == ticket.owner)
                        _automations.value.copy(creating = false, busyIds = emptySet())
                    else AutomationsUi(loadError = "Account changed. Reopen this room.")
                }
            }
        }
    }

    fun createAutomation(trigger: String, reply: String, confirmed: () -> Unit) =
        changeAutomation(confirmed = confirmed, notice = "Automation created") { repo.createAutomation(conversationId, trigger, reply).getOrThrow() }

    fun toggleAutomation(row: Automation) =
        changeAutomation(id = row.id, notice = "Automation updated") { repo.setAutomationEnabled(row.id, !row.enabled).getOrThrow() }

    fun renameAutomationTrigger(automationId: String, trigger: String, confirmed: () -> Unit) =
        changeAutomation(id = automationId, confirmed = confirmed, notice = "Trigger updated") { repo.setAutomationTrigger(automationId, trigger).getOrThrow() }

    fun deleteAutomation(automationId: String) =
        changeAutomation(id = automationId, deleting = true, notice = "Automation deleted") { repo.deleteAutomation(automationId).getOrThrow(); null }

    // R2-A item 7 - WEBHOOKS (web group-info-sheet.tsx WebhooksSection)

    data class WebhooksUi(
        val rows: List<Webhook> = emptyList(),
        val loading: Boolean = false,
        val loadError: String? = null,
        val creating: Boolean = false,
        val busy: Boolean = false,
    )

    private val _webhooks = MutableStateFlow(WebhooksUi())
    val webhooks: StateFlow<WebhooksUi> = _webhooks.asStateFlow()

    private val webhookGate = RoomControlGate { repo.attachmentSessionKey() }
    private var webhookSnapshotOwner: String? = null

    fun loadWebhooks() {
        val ticket = webhookGate.beginRead() ?: return
        if (webhookSnapshotOwner != ticket.owner) _webhooks.value = WebhooksUi()
        _webhooks.value = _webhooks.value.copy(loading = true, loadError = null, busy = false, creating = false)
        viewModelScope.launch {
            try {
                if (!webhookGate.isCurrent(ticket)) return@launch
                val rows = repo.webhooks(conversationId).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (webhookGate.isCurrent(ticket)) {
                    webhookSnapshotOwner = ticket.owner
                    _webhooks.value = _webhooks.value.copy(rows = rows)
                }
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (webhookGate.isCurrent(ticket)) _webhooks.value = _webhooks.value.copy(rows = emptyList(), loadError = error.message ?: "Could not load webhooks. Try again.")
            } finally { if (webhookGate.isCurrent(ticket)) _webhooks.value = _webhooks.value.copy(loading = false) }
        }
    }

    private fun changeWebhook(token: String? = null, confirmed: () -> Unit = {}, notice: String? = null, operation: suspend () -> Webhook?) {
        if (_webhooks.value.loading || _webhooks.value.loadError != null) return
        if (webhookSnapshotOwner != repo.attachmentSessionKey()) { loadWebhooks(); return }
        val ticket = webhookGate.beginWrite() ?: return
        _webhooks.value = _webhooks.value.copy(busy = true, creating = token == null, loading = false)
        viewModelScope.launch {
            try {
                if (!webhookGate.isCurrent(ticket)) return@launch
                val row = operation()
                currentCoroutineContext().ensureActive()
                if (!webhookGate.isCurrent(ticket)) return@launch
                // Section 12: create appends, delete filters by the (dead)
                // token, rotation updates the row IN PLACE - the row keeps its
                // createdAt-ordered slot and gains the fresh token/url/rotatedAt.
                _webhooks.value = _webhooks.value.copy(rows = if (row != null) {
                    val rows = _webhooks.value.rows
                    if (rows.any { it.id == row.id }) rows.map { if (it.id == row.id) row else it } else rows + row
                } else _webhooks.value.rows.filterNot { it.token == token })
                confirmed()
                notify(notice ?: if (row != null) "Webhook created" else "Webhook deleted")
            } catch (cancelled: CancellationException) { throw cancelled
            } catch (error: Exception) {
                if (webhookGate.isCurrent(ticket)) notify(error.message ?: "Could not change the webhook", isError = true)
            } finally {
                if (webhookGate.finishWrite(ticket)) _webhooks.value = if (repo.attachmentSessionKey() == ticket.owner)
                    _webhooks.value.copy(busy = false, creating = false)
                    else WebhooksUi(loadError = "Account changed. Reopen this room.")
            }
        }
    }

    fun retireIntegrationRequests() {
        automationGate.invalidate(); webhookGate.invalidate()
        automationSnapshotOwner = null; webhookSnapshotOwner = null
        _automations.value = AutomationsUi(); _webhooks.value = WebhooksUi()
    }

    fun createWebhook(name: String, confirmed: () -> Unit) =
        changeWebhook(confirmed = confirmed) { repo.createWebhook(conversationId, name).getOrThrow() }

    fun deleteWebhook(token: String) =
        changeWebhook(token = token) { repo.deleteWebhook(token).getOrThrow(); null }

    /** Section 12 item 7 - capability rotation: the server mints a fresh token
     * and the old ingest URL dies immediately; the row updates in place. */
    fun rotateWebhook(token: String) =
        changeWebhook(token = token, notice = "Webhook URL rotated - the old URL is dead") { repo.rotateWebhook(token).getOrThrow() }


    fun setMyPrivacy(on: Boolean) = writeMyPrivacy(on)
    fun retryMyPrivacy() = writeMyPrivacy(null)
    private fun writeMyPrivacy(on: Boolean?) {
        val target = repo.boundToCurrentAccount()
        val owner = target.viewerId ?: return
        val epoch = target.attachmentSessionKey() ?: return
        viewModelScope.launch {
            try {
                if (target.viewerId != owner || target.attachmentSessionKey() != epoch) return@launch
                val result = if (on == null) target.retryPersonalScreenPrivacy(conversationId) else target.setMyScreenPrivacy(conversationId, on)
                if (target.viewerId != owner || target.attachmentSessionKey() != epoch || repo.attachmentSessionKey() != epoch) return@launch
                result.onSuccess { load() }
                    .onFailure { notify(it.message ?: "Could not confirm screen security; your local choice is kept", isError = true) }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled } catch (error: Exception) {
                if (target.attachmentSessionKey() == epoch && repo.attachmentSessionKey() == epoch) notify(error.message ?: "Screen security could not be saved", isError = true)
            }
        }
    }

    fun setRoomPrivacy(on: Boolean, reviewed: Boolean) {
        val epoch = repo.attachmentSessionKey() ?: return
        viewModelScope.launch {
            if (repo.attachmentSessionKey() != epoch) return@launch
            val result = repo.setScreenPrivacy(conversationId, on, reviewed)
            if (repo.attachmentSessionKey() != epoch) return@launch
            result.onSuccess { notify(if (on) "Screen security on" else "Screen security off") }
                .onFailure { notify(it.message ?: "Could not update screen security", isError = true) }
            load()
        }
    }

    // R2-A item 9 - PHOTO EDIT (web room-info-page.tsx:476-484)

    private val _photoBusy = MutableStateFlow(false)
    val photoBusy: StateFlow<Boolean> = _photoBusy.asStateFlow()

    private data class PhotoReview(val signed: PulseRepository, val epoch: String, val expected: String?, val native: Boolean)
    private var photoReview: PhotoReview? = null
    private var photoJob: kotlinx.coroutines.Job? = null

    fun beginPhotoSelection(): Boolean {
        val meta = _state.value.meta ?: return false
        if (_photoBusy.value || !meta.isAdmin) return false
        val native = conversationId.startsWith("g_")
        val target = (if (native) repo.boundGroupPhoto() else repo.boundToCurrentAccount()) ?: return false
        val epoch = target.attachmentSessionKey() ?: return false
        if (repo.attachmentSessionKey() != epoch) return false
        photoReview = PhotoReview(target, epoch, meta.photo, native)
        _photoBusy.value = true
        return true
    }

    fun cancelPhotoSelection() {
        photoReview = null
        photoJob?.cancel(); photoJob = null
        _photoBusy.value = false
    }

    fun updatePhoto(uri: android.net.Uri?) {
        val review = photoReview ?: return
        if (uri == null) { cancelPhotoSelection(); return }
        fun owns() = photoReview === review && review.signed.attachmentSessionKey() == review.epoch &&
            repo.attachmentSessionKey() == review.epoch
        if (!owns()) { cancelPhotoSelection(); return }
        photoJob = viewModelScope.launch {
            try {
                require(uri.scheme == "content") { "Choose a photo from the system picker." }
                val dataUrl = MediaSupport.imageToDataUrl(appContext, uri).getOrThrow()
                currentCoroutineContext().ensureActive()
                if (!owns()) return@launch
                if (review.native) review.signed.saveReviewedGroupPhoto(conversationId, review.expected, dataUrl).getOrThrow()
                else {
                    val uploaded = review.signed.uploadMedia(dataUrl).getOrThrow()
                    if (!owns()) return@launch
                    review.signed.setGroupPhoto(conversationId, uploaded).getOrThrow()
                }
                if (owns()) { notify("Photo updated"); load() }
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (failure: Exception) {
                if (owns()) {
                    notify(failure.message ?: "Could not confirm the photo update. Review the current photo.", isError = true)
                    load()
                }
            } finally {
                if (photoReview === review) { photoReview = null; photoJob = null; _photoBusy.value = false }
            }
        }
    }

    companion object {
        /** Web room-info TTL labels (chat-room.tsx header chip parity). */
        fun ttlLabel(seconds: Int): String = when (seconds) {
            86_400 -> "24h"
            604_800 -> "7d"
            2_592_000 -> "30d"
            else -> "${seconds}s"
        }

        fun slowLabel(seconds: Int): String = when (seconds) {
            60 -> "1m"
            300 -> "5m"
            else -> "${seconds}s"
        }
    }
}

/** Server TTL presets (disappearing/route.ts - off · 24h · 7d · 30d). */
private val TTL_PRESETS = listOf(0, 86_400, 604_800, 2_592_000)

/** Server slow-mode presets (slow-mode/route.ts - off · 5 · 10 · 30 · 60 · 300). */
private val SLOW_MODE_PRESETS = listOf(0, 5, 10, 30, 60, 300)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun GroupInfoScreen(
    onBack: () -> Unit,
    /** Fired after a successful leave - the host pops back to the chats list. */
    onLeft: () -> Unit,
    viewModel: GroupInfoViewModel = hiltViewModel(),
) {
    val personalPrivacy by viewModel.personalScreenPrivacy.collectAsStateWithLifecycle()
    val state by viewModel.state.collectAsStateWithLifecycle()
    val conversation by viewModel.conversation.collectAsStateWithLifecycle()
    // R2-A items 6/7/8/9 - automations, webhooks, photo-busy state.
    val automations by viewModel.automations.collectAsStateWithLifecycle()
    val webhooks by viewModel.webhooks.collectAsStateWithLifecycle()
    val photoBusy by viewModel.photoBusy.collectAsStateWithLifecycle()
    val groupSettingBusy by viewModel.groupSettingBusy.collectAsStateWithLifecycle()
    val inviteBusy by viewModel.inviteBusy.collectAsStateWithLifecycle()
    val memberChangeBusy by viewModel.memberChangeBusy.collectAsStateWithLifecycle()
    var revokeInviteCode by remember(viewModel.conversationId) { mutableStateOf<String?>(null) }
    revokeInviteCode?.let { reviewed ->
        AlertDialog(onDismissRequest = { revokeInviteCode = null },
            title = { Text("Disable this group link?") },
            text = { Text("Anyone with this link will no longer be able to use it. Current members stay in the group.") },
            confirmButton = { TextButton(onClick = { revokeInviteCode = null; viewModel.revokeInvite(reviewed) }) { Text("Disable link") } },
            dismissButton = { TextButton(onClick = { revokeInviteCode = null }) { Text("Cancel") } })
    }
    // R2-C item 1 - the DM room-info surface (conv theme + mute state).
    val convThemes by viewModel.convThemes.collectAsStateWithLifecycle()
    val globalWallpaper by viewModel.globalWallpaper.collectAsStateWithLifecycle()
    val snackbar = remember { SnackbarHostState() }
    // R46 section-5 re-audit: the invite code is a room-access credential
    // copied out of the app - it rides the sensitive clip flag.
    val copyContext = LocalContext.current
    val scope = rememberCoroutineScope()

    var renameOpen by remember { mutableStateOf(false) }
    var addMembersOpen by remember { mutableStateOf(false) }
    var leaveConfirmOpen by remember { mutableStateOf(false) }
    var kickTarget by remember { mutableStateOf<ConversationMember?>(null) }
    // R2-C item 1 - the DM theme sheet.
    var themeOpen by remember { mutableStateOf(false) }

    // R2-A item 9 - the admin photo picker (web room-info "Edit photo"
    // overlay): pick → upload → PATCH photo (conversion lives in the VM).
    val photoPicker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia(), viewModel::updatePhoto)

    androidx.compose.runtime.DisposableEffect(viewModel) {
        onDispose { viewModel.cancelPhotoSelection(); viewModel.retireIntegrationRequests() }
    }
    LaunchedEffect(Unit) {
        viewModel.load()
        viewModel.loadAutomations()
        viewModel.loadWebhooks()
    }
    LaunchedEffect(state.left) { if (state.left) onLeft() }
    LaunchedEffect(state.notice) {
        val notice = state.notice ?: return@LaunchedEffect
        snackbar.showSnackbar(notice, withDismissAction = false)
        viewModel.consumeNotice()
    }

    val meta = state.meta
    val isAdmin = meta?.isAdmin == true
    val myId = viewModel.viewerId
    // R2-C item 1 - the DM room-info adaptation (web room-info-page.tsx
    // serves DMs too): partner header, TTL, screen security, theme, mute;
    // members / invite / roles / announcement / leave stay group-only.
    val isDm = conversation?.kind == Conversation.Kind.DM
    val partner = conversation?.members?.firstOrNull { it.id != myId }

    // R2-C item 8 - member-list search, surfaced ONLY past 8 members
    // (web room-info-page.tsx:320-331 threshold); filters name (the native
    // member row carries no username - honest single-field filter).
    var memberFilter by remember { mutableStateOf("") }
    val allMembers = conversation?.members ?: emptyList()
    val memberQuery = memberFilter.trim().lowercase()
    val visibleMembers = if (allMembers.size <= 8 || memberQuery.isEmpty()) {
        allMembers
    } else {
        allMembers.filter { it.name.lowercase().contains(memberQuery) }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(if (isDm) "Chat info" else "Group info", fontWeight = FontWeight.SemiBold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(PulseIcons.ChevronLeft, contentDescription = "Back")
                    }
                },
            )
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { padding ->
        if (state.loading && conversation == null) {
            Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
            return@Scaffold
        }
        LazyColumn(
            Modifier.fillMaxSize().padding(padding),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            // identity card
            item {
                Surface(
                    shape = RoundedCornerShape(18.dp),
                    color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f),
                    modifier = Modifier.fillMaxWidth(),
                ) {
                    Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        if (isDm) {
                            // R2-C item 1 - partner header: avatar + name.
                            PulseAvatar(
                                name = partner?.name ?: conversation?.title ?: "Chat",
                                colorHex = partner?.color ?: conversation?.accentColor,
                                size = 56.dp,
                                isGroup = false,
                                avatarPath = partner?.avatar,
                                avatarSubject = partner?.id,
                            )
                        } else {
                            // R2-A item 9 - the live photo when one is set (web
                            // GroupAvatar photo parity), else the letter avatar.
                            val photo = conversation?.avatar
                            if (photo != null && viewModel.conversationId.startsWith("g_")) {
                                Box(Modifier.size(56.dp).clip(androidx.compose.foundation.shape.CircleShape)) {
                                    PulseAvatar(conversation?.title ?: "Group", conversation?.accentColor, size = 56.dp, isGroup = true)
                                    ProtectedGroupPhoto(viewModel.conversationId, photo, "Group photo", Modifier.matchParentSize())
                                }
                            } else if (photo != null) {
                                AsyncImage(
                                    model = app.pulse.core.PulseEndpoints.http(photo),
                                    contentDescription = "${conversation?.title ?: "Group"} photo",
                                    contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                                    modifier = Modifier.size(56.dp).clip(androidx.compose.foundation.shape.CircleShape),
                                )
                            } else {
                                PulseAvatar(
                                    name = conversation?.title ?: "Group",
                                    colorHex = conversation?.accentColor,
                                    size = 56.dp,
                                    isGroup = true,
                                )
                            }
                        }
                        Spacer(Modifier.width(12.dp))
                        Column(Modifier.weight(1f)) {
                            Text(
                                if (isDm) partner?.name ?: conversation?.title ?: "Chat" else conversation?.title ?: "Group",
                                style = MaterialTheme.typography.titleMedium,
                                fontWeight = FontWeight.SemiBold,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            Text(
                                if (isDm) {
                                    "Direct message"
                                } else {
                                    "${conversation?.memberIds?.size ?: 0} members" +
                                        if (meta?.broadcastMode == true) " · announcement" else ""
                                },
                                style = MaterialTheme.typography.labelMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        // Group-only identity controls (DMs have neither) -
                        // R2-A item 9 photo edit + rename, admins of ANY group.
                        if (!isDm && isAdmin) {
                            IconButton(
                                onClick = {
                                    if (viewModel.beginPhotoSelection()) {
                                        try { photoPicker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) }
                                        catch (_: Exception) { viewModel.cancelPhotoSelection() }
                                    }
                                },
                                enabled = !photoBusy,
                            ) {
                                if (photoBusy) {
                                    CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
                                } else {
                                    Icon(
                                        PulseIcons.Camera,
                                        contentDescription = if (conversation?.avatar != null) "Edit group photo" else "Add group photo",
                                    )
                                }
                            }
                        }
                        if (!isDm && isAdmin) {
                            IconButton(enabled = !groupSettingBusy, onClick = { renameOpen = true }) {
                                Icon(PulseIcons.Pencil, contentDescription = "Rename group")
                            }
                        }
                    }
                }
            }

            // R2-A item 8 - screen security (web room-info-page.tsx:973-1023:
            // per-VIEWER switch first, then the room-wide switch)
            item {
                Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                    Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(PulseIcons.EyeOff, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                            Spacer(Modifier.width(8.dp))
                            Column(Modifier.weight(1f)) {
                                Text("Screen security", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                Text(
                                    "Hide messages when you leave the app",
                                    fontSize = 11.5.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                            Switch(
                                checked = personalPrivacy.on ?: true,
                                onCheckedChange = { viewModel.setMyPrivacy(it) },
                            )
                        }
                        if (personalPrivacy.unreadable) {
                            Text("Saved screen-security choices could not be read. Protection remains on.",
                                style = MaterialTheme.typography.bodySmall)
                        }
                        if (personalPrivacy.pending) {
                            TextButton(onClick = viewModel::retryMyPrivacy) { Text("Retry screen-security sync") }
                        }
                        HorizontalDivider()
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Column(Modifier.weight(1f)) {
                                Text("Screen security for everyone", fontWeight = FontWeight.SemiBold, fontSize = 13.5.sp)
                                Text(
                                    "The whole room veils - any participant can toggle it",
                                    fontSize = 11.5.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                            Switch(
                                checked = meta?.screenPrivacy == true,
                                enabled = meta != null,
                                onCheckedChange = { on -> meta?.let { viewModel.setRoomPrivacy(on, it.screenPrivacy) } },
                            )
                        }
                    }
                }
            }

            // R2-C item 1 - mute notifications (web room-info-page.tsx
            // :858-901 - the per-user watermark API; presets 8h · 1w · always)
            item {
                val mutedUntil = conversation?.mutedUntilEpoch ?: 0
                val isMuted = mutedUntil > System.currentTimeMillis()
                Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                    Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(
                            if (isMuted) PulseIcons.BellOff else PulseIcons.Bell,
                            contentDescription = null,
                            tint = if (isMuted) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(18.dp),
                        )
                        Spacer(Modifier.width(8.dp))
                        Column(Modifier.weight(1f)) {
                            Text(
                                if (isMuted) "Notifications muted" else "Mute notifications",
                                fontWeight = FontWeight.SemiBold,
                                fontSize = 14.sp,
                            )
                            Text(
                                if (isMuted) "Muted for this chat" else "Presets mute pings from this chat",
                                fontSize = 11.5.sp,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        if (isMuted) {
                            TextButton(onClick = { viewModel.setMute(null) }) { Text("Unmute") }
                        } else {
                            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                listOf("8h" to "8h", "1w" to "1w", "always" to "Always").forEach { (preset, label) ->
                                    AssistChip(onClick = { viewModel.setMute(preset) }, label = { Text(label, fontSize = 11.sp) })
                                }
                            }
                        }
                    }
                }
            }

            // R2-C item 1 - DM chat theme entry (web room-info-page.tsx
            // :1176-1200; groups reach the same sheet from the room header)
            if (isDm) {
                item {
                    Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                        Row(
                            Modifier.fillMaxWidth().clickable { themeOpen = true }.padding(14.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Icon(PulseIcons.Palette, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                            Spacer(Modifier.width(8.dp))
                            Column(Modifier.weight(1f)) {
                                Text("Chat theme", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                Text(
                                    if (convThemes[viewModel.conversationId] == null) "Following the Appearance default" else "Custom for this chat only",
                                    fontSize = 11.5.sp,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                                )
                            }
                            Icon(PulseIcons.ChevronLeft, contentDescription = null, modifier = Modifier.size(16.dp).rotate(180f), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }

            // admin: invite link (groups only - DMs have no invites)
            if (isAdmin && !isDm) {
                item {
                    Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                        Column(Modifier.fillMaxWidth().padding(14.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(PulseIcons.Link, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                                Spacer(Modifier.width(8.dp))
                                Text("Invite link", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                Spacer(Modifier.weight(1f))
                                if (meta?.inviteCode != null) {
                                    TextButton(enabled = !inviteBusy, onClick = { viewModel.createInvite(regenerate = true) }) {
                                        Icon(PulseIcons.Sparkle, contentDescription = null, modifier = Modifier.size(14.dp))
                                        Spacer(Modifier.width(4.dp))
                                        Text("Regenerate", fontSize = 12.sp)
                                    }
                                } else {
                                    Button(enabled = !inviteBusy, onClick = { viewModel.createInvite(regenerate = false) }) {
                                        Text("Create", fontSize = 12.sp)
                                    }
                                }
                            }
                            val code = meta?.inviteCode
                            if (code != null) {
                                Surface(
                                    shape = RoundedCornerShape(12.dp),
                                    color = MaterialTheme.colorScheme.surface,
                                    modifier = Modifier.fillMaxWidth(),
                                ) {
                                    Row(
                                        Modifier.padding(horizontal = 10.dp, vertical = 8.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                    ) {
                                        Text(
                                            "pulse://invite/$code",
                                            fontSize = 12.sp,
                                            maxLines = 1,
                                            overflow = TextOverflow.Ellipsis,
                                            modifier = Modifier.weight(1f),
                                        )
                                        TextButton(enabled = !inviteBusy, onClick = {
                                            app.pulse.ui.text.SensitiveClipboard.copy(copyContext, "invite-code", "pulse://invite/$code")
                                            scope.launch { snackbar.showSnackbar("Invite link copied", withDismissAction = false) }
                                        }) {
                                            Icon(PulseIcons.Copy, contentDescription = null, modifier = Modifier.size(14.dp))
                                            Spacer(Modifier.width(4.dp))
                                            Text("Copy", fontSize = 12.sp)
                                        }
                                    }
                                }
                                if (viewModel.conversationId.startsWith("g_")) {
                                    TextButton(enabled = !inviteBusy, onClick = { revokeInviteCode = code }) {
                                        Text("Disable link")
                                    }
                                }
                            }
                            if (viewModel.conversationId.startsWith("g_")) Text(
                                "New links last 30 days and work for accepted connections of a group admin.",
                                style = MaterialTheme.typography.bodySmall,
                            )
                        }
                    }
                }
            }

            // F-MS-19 disappearing TTL picker (any participant)
            item {
                Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                    Column(Modifier.fillMaxWidth().padding(14.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Icon(PulseIcons.Clock, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                            Spacer(Modifier.width(8.dp))
                            Text("Disappearing messages", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                        }
                        Text(
                            "New messages are erased after the window passes. Applies to messages sent after the change.",
                            fontSize = 11.5.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.padding(top = 2.dp),
                        )
                        Row(
                            Modifier.horizontalScroll(rememberScrollState()).padding(top = 8.dp),
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            TTL_PRESETS.forEach { preset ->
                                val active = meta?.ttlSeconds == preset
                                AssistChip(
                                    onClick = { meta?.let { viewModel.setTtl(preset, it) } },
                                    enabled = meta?.roomTimerReview != null && !state.loading && !state.ttlPending && !active,
                                    label = {
                                        Text(
                                            if (preset == 0) "Off" else GroupInfoViewModel.ttlLabel(preset),
                                            fontWeight = if (active) FontWeight.Bold else FontWeight.Medium,
                                        )
                                    },
                                    leadingIcon = if (active) {
                                        { Icon(PulseIcons.Check, contentDescription = null, modifier = Modifier.size(14.dp)) }
                                    } else null,
                                )
                            }
                        }
                    }
                }
            }

            // admin: announcement + slow mode (groups only)
            if (isAdmin && !isDm) {
                item {
                    Surface(shape = RoundedCornerShape(18.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)) {
                        Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(PulseIcons.Megaphone, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                                Spacer(Modifier.width(8.dp))
                                Column(Modifier.weight(1f)) {
                                    Text("Announcement mode", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                    Text("Only admins can post", fontSize = 11.5.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                                Switch(checked = meta?.broadcastMode == true, enabled = !groupSettingBusy && meta != null,
                                    onCheckedChange = { next -> meta?.let { viewModel.setBroadcast(it.broadcastMode, next) } })
                            }
                            HorizontalDivider()
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(PulseIcons.Clock, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
                                Spacer(Modifier.width(8.dp))
                                Column(Modifier.weight(1f)) {
                                    Text("Slow mode", fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                    Text("Members wait between sends", fontSize = 11.5.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                }
                            }
                            Row(
                                Modifier.horizontalScroll(rememberScrollState()),
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                SLOW_MODE_PRESETS.forEach { preset ->
                                    val active = (meta?.slowModeSeconds ?: 0) == preset
                                    AssistChip(
                                        onClick = { meta?.let { viewModel.setSlowMode(preset, it.slowModeSeconds) } },
                                        enabled = meta != null && !groupSettingBusy,
                                        label = {
                                            Text(
                                                if (preset == 0) "Off" else GroupInfoViewModel.slowLabel(preset),
                                                fontWeight = if (active) FontWeight.Bold else FontWeight.Medium,
                                            )
                                        },
                                        leadingIcon = if (active) {
                                            { Icon(PulseIcons.Check, contentDescription = null, modifier = Modifier.size(14.dp)) }
                                        } else null,
                                    )
                                }
                            }
                        }
                    }
                }
            }

            // R2-A item 6 - AUTOMATIONS (admin manages; members read)
            item {
                AutomationsSection(
                    isAdmin = isAdmin,
                    state = automations,
                    onCreate = viewModel::createAutomation,
                    onToggle = viewModel::toggleAutomation,
                    onRename = viewModel::renameAutomationTrigger,
                    onDelete = viewModel::deleteAutomation,
                    onLoad = viewModel::loadAutomations,
                )
            }

            // R2-A item 7 - WEBHOOKS (admin-only posting credentials)
            item {
                WebhooksSection(
                    isAdmin = isAdmin,
                    state = webhooks,
                    onCreate = viewModel::createWebhook,
                    onDelete = viewModel::deleteWebhook,
                    onRotate = viewModel::rotateWebhook,
                    onLoad = viewModel::loadWebhooks,
                    onNotice = { text, _ ->
                        scope.launch { snackbar.showSnackbar(text, withDismissAction = false) }
                    },
                )
            }

            // members (groups only - DMs render the partner header)
            if (!isDm) {
                item {
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 4.dp)) {
                        Icon(PulseIcons.Shield, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(16.dp))
                        Spacer(Modifier.width(6.dp))
                        Text("Members · ${conversation?.memberIds?.size ?: 0}", fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                        Spacer(Modifier.weight(1f))
                        if (isAdmin) {
                            TextButton(onClick = {
                                viewModel.loadDirectory()
                                addMembersOpen = true
                            }) {
                                Icon(PulseIcons.Plus, contentDescription = null, modifier = Modifier.size(16.dp))
                                Spacer(Modifier.width(4.dp))
                                Text("Add", fontSize = 12.sp)
                            }
                        }
                    }
                }
                // R2-C item 8 - member search, ONLY past 8 members (web
                // room-info-page.tsx:320-331 threshold).
                if (allMembers.size > 8) {
                    item {
                        OutlinedTextField(
                            value = memberFilter,
                            onValueChange = { memberFilter = it },
                            singleLine = true,
                            placeholder = { Text("Search members", fontSize = 13.sp) },
                            leadingIcon = { Icon(PulseIcons.Search, contentDescription = null, modifier = Modifier.size(16.dp)) },
                            trailingIcon = {
                                if (memberFilter.isNotEmpty()) {
                                    IconButton(onClick = { memberFilter = "" }) {
                                        Icon(PulseIcons.X, contentDescription = "Clear member search", modifier = Modifier.size(14.dp))
                                    }
                                }
                            },
                            modifier = Modifier.fillMaxWidth(),
                        )
                    }
                }
                items(visibleMembers, key = { it.id }) { member ->
                val isMe = member.id == myId
                Column {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        PulseAvatar(name = member.name, colorHex = member.color, size = 38.dp,
                            avatarPath = member.avatar, avatarSubject = member.id)
                        Spacer(Modifier.width(10.dp))
                        Column(Modifier.weight(1f)) {
                            Text(
                                member.name + if (isMe) " (you)" else "",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.Medium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                            if (member.role == "admin") {
                                Text("Admin", fontSize = 11.sp, color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.SemiBold)
                            }
                        }
                        // Admin-only governance on OTHERS - hidden by role (web parity).
                        if (isAdmin && !isMe && (!viewModel.conversationId.startsWith("g_") || member.role in setOf("admin", "member"))) {
                            if (member.role == "admin") {
                                TextButton(enabled = !memberChangeBusy, onClick = { viewModel.setRole(member, promote = false) }) {
                                    Text("Demote", fontSize = 12.sp)
                                }
                            } else {
                                TextButton(enabled = !memberChangeBusy, onClick = { viewModel.setRole(member, promote = true) }) {
                                    Text("Promote", fontSize = 12.sp)
                                }
                                IconButton(enabled = !memberChangeBusy, onClick = { kickTarget = member }) {
                                    Icon(
                                        PulseIcons.PersonRemove,
                                        contentDescription = "Remove ${member.name}",
                                        tint = MaterialTheme.colorScheme.error,
                                        modifier = Modifier.size(18.dp),
                                    )
                                }
                            }
                        }
                    }
                    HorizontalDivider(Modifier.padding(top = 8.dp), color = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f))
                }
                }
            }

            // leave (groups only)
            if (!isDm) {
                item {
                    Spacer(Modifier.height(8.dp))
                    Button(
                        onClick = { leaveConfirmOpen = true },
                        colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error),
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        Icon(PulseIcons.Logout, contentDescription = null, modifier = Modifier.size(18.dp))
                        Spacer(Modifier.width(8.dp))
                        Text("Leave group")
                    }
                    Spacer(Modifier.height(24.dp))
                }
            }
        }
    }

    // dialogs

    if (renameOpen) {
        val reviewedName = remember { conversation?.title.orEmpty() }
        var name by remember { mutableStateOf(reviewedName) }
        // Section 13 item 11 - audited, NOT protected: group management UI
        // (title/members), never message content or attachments.
        AlertDialog(
            onDismissRequest = { renameOpen = false },
            title = { Text("Rename group") },
            text = {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    singleLine = true,
                    label = { Text("Group name") },
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        renameOpen = false
                        if (name.isNotBlank()) viewModel.rename(reviewedName, name.trim())
                    },
                    enabled = name.isNotBlank(),
                ) { Text("Rename") }
            },
            dismissButton = { TextButton(onClick = { renameOpen = false }) { Text("Cancel") } },
        )
    }

    if (addMembersOpen) {
        val picked = remember { mutableStateOf(setOf<String>()) }
        // Section 13 item 11 - audited, NOT protected: a contact directory picker
        // (roster metadata only), never room message content.
        AlertDialog(
            onDismissRequest = { addMembersOpen = false },
            title = { Text("Add members") },
            text = {
                if (state.directory.isEmpty()) {
                    Text("No contacts left to add.")
                } else {
                    LazyColumn(modifier = Modifier.height(320.dp)) {
                        items(state.directory, key = { it.id }) { user ->
                            Row(
                                Modifier.fillMaxWidth().clickable {
                                    picked.value = picked.value.toMutableSet().apply {
                                        if (!add(user.id)) remove(user.id)
                                    }
                                },
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                PulseAvatar(name = user.name, colorHex = user.color, size = 34.dp,
                                    avatarPath = user.avatar, avatarSubject = user.id)
                                Spacer(Modifier.width(10.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(user.name, fontSize = 14.sp)
                                    if (user.handle.isNotBlank()) {
                                        Text("@${user.handle}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                }
                                Checkbox(checked = user.id in picked.value, onCheckedChange = null)
                            }
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        addMembersOpen = false
                        if (picked.value.isNotEmpty()) viewModel.addMembers(picked.value.toList())
                    },
                    enabled = picked.value.isNotEmpty(),
                ) { Text("Add (${picked.value.size})") }
            },
            dismissButton = { TextButton(onClick = { addMembersOpen = false }) { Text("Cancel") } },
        )
    }

    if (leaveConfirmOpen) {
        // Section 13 item 11 - audited, NOT protected: static leave-group copy.
        AlertDialog(
            onDismissRequest = { leaveConfirmOpen = false },
            title = { Text("Leave group?") },
            text = {
                Text(
                    if (isAdmin) {
                        "You are an admin. If no one else holds the flag, the longest-standing member is promoted automatically."
                    } else {
                        "You'll stop receiving messages from this group. History stays put."
                    },
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    leaveConfirmOpen = false
                    viewModel.leave()
                }) { Text("Leave", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = { leaveConfirmOpen = false }) { Text("Cancel") } },
        )
    }

    kickTarget?.let { member ->
        // Section 13 item 11 - audited, NOT protected: a member name (roster
        // metadata), never message content.
        AlertDialog(
            onDismissRequest = { kickTarget = null },
            title = { Text("Remove ${member.name}?") },
            text = { Text(if (viewModel.conversationId.startsWith("g_"))
                "They will lose access to this group and cannot rejoin with a link."
                else "They will lose access to this group.") },
            confirmButton = {
                TextButton(onClick = {
                    kickTarget = null
                    viewModel.kick(member)
                }) { Text("Remove", color = MaterialTheme.colorScheme.error) }
            },
            dismissButton = { TextButton(onClick = { kickTarget = null }) { Text("Cancel") } },
        )
    }

    // R2-C item 1 - the DM chat-theme sheet (the SAME ConvThemeSheet the
    // room header mounts; every tap commits through the prefs store).
    if (themeOpen) {
        ConvThemeSheet(
            globalWallpaper = globalWallpaper,
            roomId = viewModel.conversationId,
            review = viewModel::reviewConvTheme,
            commit = viewModel::applyReviewedConvTheme,
            retry = viewModel::retryConvTheme,
            onDismiss = { themeOpen = false },
        )
    }
}
