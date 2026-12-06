package app.pulse.feature.settings

import android.content.Context
import coil.imageLoader
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.pulse.core.PulseEndpoints
import app.pulse.domain.model.Conversation
import app.pulse.domain.model.UserProfile
import app.pulse.domain.model.UserStats
import app.pulse.domain.repository.PulsePrefsStore
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.PulseWave8Logic
import app.pulse.protocol.WirePulsePrefs
import app.pulse.protocol.settingsFieldNames
import dagger.hilt.android.lifecycle.HiltViewModel
import java.io.IOException
import java.net.URL
import javax.inject.Inject
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

// Settings shells share the process-wide Coil loader; serialize its maintenance.
private val imageCacheAccess = Mutex()
private val clearingSharedImageCache = MutableStateFlow(false)
private val sharedImageCacheGeneration = MutableStateFlow(0L)

/**
 * Wave 8 - the Settings surfaces' state holder (root + all nine sections).
 *
 * Prefs pipeline (web parity with src/lib/prefs.ts): every toggle applies
 * locally FIRST (optimistic), then PATCHes /api/settings; a failed PATCH
 * keeps the local change and raises the honest offline hint. Quiet hours +
 * haptics never ride the server blob (web keeps them in pulse.settings.v1).
 */
@HiltViewModel
class SettingsViewModel @Inject constructor(
    private val repo: PulseRepository,
    private val prefs: PulsePrefsStore,
    @dagger.hilt.android.qualifiers.ApplicationContext private val appContext: Context,
) : ViewModel() {

    internal val roomTimerRepository: PulseRepository get() = repo

    // viewer identity (Account section)

    val viewerId: StateFlow<String?> = prefs.viewerId
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    val viewerName: StateFlow<String?> = prefs.viewerName
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    private val _viewerProfile = MutableStateFlow<UserProfile?>(null)

    /** Live profile row for the Account card (@handle + avatar). */
    val viewerProfile: StateFlow<UserProfile?> = _viewerProfile.asStateFlow()

    // user preferences blob (server-backed)

    val pulsePrefs: StateFlow<WirePulsePrefs> = repo.pulsePrefs
        .stateIn(viewModelScope, SharingStarted.Eagerly, PulseWave8Logic.PRIVATE_DEFAULTS)

    // Network failures belong to the durable journal, not a sticky view-local
    // flag: a Retry from another settings surface must clear the same notice.
    private val unsavedSettingsFields = MutableStateFlow<Set<String>>(emptySet())
    val prefsLocalFailure: StateFlow<Boolean> = unsavedSettingsFields.map { it.isNotEmpty() }
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)
    val prefsOffline: StateFlow<Boolean> = repo.observePendingSettings()
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    // local-only settings (web pulse.settings.v1 parity)

    val hapticsOn: StateFlow<Boolean> = prefs.hapticsOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, true)

    /** R14 - device ding master (web pulse.settings.v1 soundOn, default true). */
    val soundOn: StateFlow<Boolean> = prefs.soundOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, true)

    // remote push status (R9 - honest device state, mirrors the iOS row)
    // Device state, not a preference: :app publishes snapshots into the domain
    // holder at every push-wiring transition (init / sync / new-token /
    // sign-out). An unarmed build reports Off - nothing is faked.

    val pushStatus = app.pulse.domain.push.PulsePushStatus.changes

    fun resyncPush() {
        app.pulse.domain.push.PulsePushStatus.requestResync()
    }

    val quietHoursOn: StateFlow<Boolean> = prefs.quietHoursOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    val quietStart: StateFlow<String> = prefs.quietStart
        .stateIn(viewModelScope, SharingStarted.Eagerly, "22:00")

    val quietEnd: StateFlow<String> = prefs.quietEnd
        .stateIn(viewModelScope, SharingStarted.Eagerly, "07:00")

    /** LOCAL reduced-motion override (drives ambient field + particles NOW). */
    val reducedMotion: StateFlow<Boolean> = prefs.reducedMotion
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    /** Appearance - the existing darkOverride pref (shared with Profile). */
    val darkOverride: StateFlow<String> = prefs.darkOverride
        .stateIn(viewModelScope, SharingStarted.Eagerly, "system")

    /** Appearance - the existing ambient FX pref (shared with Profile). */
    val fxMode: StateFlow<String> = prefs.fxMode
        .stateIn(viewModelScope, SharingStarted.Eagerly, "aurora")

    /** R2-C item 3 - the design language (web pulse.uiTheme.v2 value string). */
    val uiTheme: StateFlow<String> = prefs.uiTheme
        .stateIn(viewModelScope, SharingStarted.Eagerly, "glass")

    /** R4-B item 3 - the navigation architecture (web pulse.navStyle.v2 parity). */
    val navStyle: StateFlow<app.pulse.protocol.PulseNavStyle> = prefs.navStyle
        .stateIn(viewModelScope, SharingStarted.Eagerly, app.pulse.protocol.PulseNavStyle.CAPSULE)

    /**
     * R10-a - biometric App lock (device-local DataStore flag, same block as
     * haptics/quiet-hours; never the server blob). The MainActivity lock gate
     * reads the SAME flow through [app.pulse.android.security.PulseAppLock].
     */
    val appLockEnabled: StateFlow<Boolean> = prefs.appLockEnabled
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    /** Real-time & Voice - live relay truth. */
    val connected: StateFlow<Boolean> = repo.observeConnected()
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    /**
     * R7 item 6 - "People online now" (web settings-screen.tsx:1419-1424):
     * the SAME live presence flow the room presence chips consume, reduced to
     * a count for the trailing badge.
     */
    val onlineCount: StateFlow<Int> = repo.observePresence()
        .map { it.size }
        .stateIn(viewModelScope, SharingStarted.Eagerly, 0)

    /**
     * R15 - web "Device network" row parity (settings-screen.tsx:1483-1492):
     * navigator.onLine equivalent - the CONNECTIVITY_SERVICE active-network
     * validated-internet truth, re-evaluated on every network callback. This is
     * DEVICE truth, independent of the socket relay above it.
     */
    private val _deviceOnline = MutableStateFlow(true)

    val deviceOnline: StateFlow<Boolean> = _deviceOnline.asStateFlow()

    private fun refreshDeviceOnline() {
        runCatching {
            val cm = appContext.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            _deviceOnline.value = cm.activeNetwork?.let { net ->
                cm.getNetworkCapabilities(net)
                    ?.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED) == true
            } ?: false
        }
    }

    private val footprintLoader = SettingsFootprintLoader(repo, viewModelScope)
    val footprintStats = footprintLoader.state
    private var networkRegistration: Pair<ConnectivityManager, ConnectivityManager.NetworkCallback>? = null

    init {
        viewModelScope.launch {
            var previousOwner: Pair<String?, String?>? = null
            prefs.viewerId.collectLatest { id ->
                val target = repo.boundToCurrentAccount()
                val epoch = target.attachmentSessionKey()
                val owner = id to epoch
                if (owner != previousOwner) {
                    previousOwner = owner
                    _viewerProfile.value = null
                    footprintLoader.reset()
                    unsavedSettingsFields.value = emptySet()
                }
                if (id == null || target.viewerId != id || epoch == null) {
                    _viewerProfile.value = null
                    return@collectLatest
                }
                try {
                    val loaded = target.userProfile(id).getOrThrow()
                    currentCoroutineContext().ensureActive()
                    if (target.viewerId == id && target.attachmentSessionKey() == epoch && loaded.id == id) {
                        _viewerProfile.value = loaded
                    }
                } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) {
                    // Keep only this owner's last confirmed cached profile, if any.
                }
            }
        }
        // R15 - device-network tracker (web navigator.onLine parity).
        refreshDeviceOnline()
        runCatching {
            val cm = appContext.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            val request = NetworkRequest.Builder()
                .addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                .build()
            val callback = object : ConnectivityManager.NetworkCallback() {
                override fun onAvailable(network: Network) { refreshDeviceOnline() }
                override fun onLost(network: Network) { refreshDeviceOnline() }
                override fun onCapabilitiesChanged(network: Network, caps: NetworkCapabilities) { refreshDeviceOnline() }
            }
            cm.registerNetworkCallback(request, callback)
            networkRegistration = cm to callback
        }
    }

    // prefs mutations (optimistic local FIRST, then PATCH)

    fun setBubbleRadius(value: String) = updatePrefs(WirePulsePrefs(bubbleRadius = value))
    fun setDensity(value: String) = updatePrefs(WirePulsePrefs(density = value))
    fun setWallpaper(value: String) = updatePrefs(WirePulsePrefs(wallpaper = value))
    fun setNotifPreviews(value: Boolean) = updatePrefs(WirePulsePrefs(notifPreviews = value))
    fun setNotifSound(value: Boolean) = updatePrefs(WirePulsePrefs(notifSound = value))
    fun setNotifVibrate(value: Boolean) = updatePrefs(WirePulsePrefs(notifVibrate = value))
    fun setLastSeenVisible(value: Boolean) = updatePrefs(WirePulsePrefs(lastSeenVisible = value))
    fun setReadReceipts(value: Boolean) = updatePrefs(WirePulsePrefs(readReceipts = value))
    /** Section 9 item 3: story-view receipts disclosure (server-enforced). */
    fun setStoryViewReceipts(value: Boolean) = updatePrefs(WirePulsePrefs(storyViewReceipts = value))
    fun setTypingVisible(value: Boolean) = updatePrefs(WirePulsePrefs(typingVisible = value))

    /**
     * Reduced motion - dual-write: the LOCAL device pref drives the ambient
     * field/particles immediately, the server blob keeps cross-platform parity.
     */
    fun setReducedMotion(value: Boolean) {
        viewModelScope.launch { prefs.setReducedMotion(value) }
        updatePrefs(WirePulsePrefs(reducedMotion = value))
    }

    /**
     * R14 gap 9 - Ambient FX - dual-write EXACTLY like reduced motion above:
     * the LOCAL device pref drives the AGSL shaders immediately, and the
     * server blob now ALSO gets the patch (the wire builder already carried
     * the "fx.webglMode" key - Wave8Dtos.toPatchJson - it was simply never
     * sent).
     */
    fun setFxMode(value: String) {
        viewModelScope.launch { prefs.setFxMode(value) }
        updatePrefs(WirePulsePrefs(fxWebglMode = value))
    }

    fun retryPreferences() = updatePrefs(null)

    private fun updatePrefs(patch: WirePulsePrefs?) {
        val target = repo.boundToCurrentAccount()
        val owner = target.viewerId ?: return
        val epoch = target.attachmentSessionKey() ?: return
        fun current() = target.viewerId == owner && target.attachmentSessionKey() == epoch
        viewModelScope.launch {
            try {
                currentCoroutineContext().ensureActive()
                if (!current()) return@launch
                val result = if (patch == null) target.retryPendingSettings() else target.updatePulsePrefs(patch)
                currentCoroutineContext().ensureActive()
                if (!current()) return@launch
                val fields = patch?.settingsFieldNames().orEmpty()
                unsavedSettingsFields.value = if (result.exceptionOrNull() is app.pulse.domain.repository.SettingsPersistenceFailure) {
                    unsavedSettingsFields.value + fields
                } else {
                    // Local staging succeeded, including when HTTP later failed.
                    // Unrelated successes cannot erase a failed local choice.
                    unsavedSettingsFields.value - fields
                }
            } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) {
                if (current()) unsavedSettingsFields.value += patch?.settingsFieldNames().orEmpty()
            }
        }
    }

    // local settings setters

    fun setHapticsOn(value: Boolean) {
        viewModelScope.launch { prefs.setHapticsOn(value) }
    }

    /** R14 - the device ding master (local-only; the web keeps it in pulse.settings.v1). */
    fun setSoundOn(value: Boolean) {
        viewModelScope.launch { prefs.setSoundOn(value) }
    }

    fun setQuietHoursOn(value: Boolean) {
        viewModelScope.launch { prefs.setQuietHoursOn(value) }
    }

    fun setQuietStart(value: String) {
        viewModelScope.launch { prefs.setQuietStart(value) }
    }

    fun setQuietEnd(value: String) {
        viewModelScope.launch { prefs.setQuietEnd(value) }
    }

    fun setDarkOverride(value: String) {
        viewModelScope.launch { prefs.setDarkOverride(value) }
    }

    /** R14 gap 10 - the default chats-list filter (SAME device key the chats chips write). */
    val chatsListFilter: StateFlow<String> = prefs.chatsListFilter
        .stateIn(viewModelScope, SharingStarted.Eagerly, "all")

    fun setChatsListFilter(value: String) {
        viewModelScope.launch { prefs.setChatsListFilter(value) }
    }

    /** R2-C item 3 - design-language swap; the shell re-reads it live. */
    private val _appearanceSaveFailed = MutableStateFlow(false)
    val appearanceSaveFailed: StateFlow<Boolean> = _appearanceSaveFailed
    private var appearanceWriteVersion = 0L

    val raisedContrast=prefs.raisedContrast.stateIn(viewModelScope,SharingStarted.Eagerly,false)
    private val _contrastSaveFailed=MutableStateFlow(false)
    val contrastSaveFailed=_contrastSaveFailed.asStateFlow()
    fun setRaisedContrast(value:Boolean){
        viewModelScope.launch{
            _contrastSaveFailed.value=false
            try{prefs.setRaisedContrast(value)}
            catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
            catch(_:Exception){_contrastSaveFailed.value=true}
        }
    }
    val textSizeFloor=prefs.textSizeFloor.stateIn(viewModelScope,SharingStarted.Eagerly,"system")
    private val _textSizeSaveFailed=MutableStateFlow(false)
    val textSizeSaveFailed=_textSizeSaveFailed.asStateFlow()
    fun setTextSizeFloor(value:String){
        viewModelScope.launch{
            _textSizeSaveFailed.value=false
            try{prefs.setTextSizeFloor(value)}
            catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
            catch(_:Exception){_textSizeSaveFailed.value=true}
        }
    }

    suspend fun readDevicePreferenceBackup() = prefs.readDevicePreferenceBackup()
    suspend fun restoreDevicePreferenceBackup(owner: String, expected: app.pulse.domain.settings.DevicePreferenceBackup, value: app.pulse.domain.settings.DevicePreferenceBackup) =
        prefs.restoreDevicePreferenceBackup(owner, expected, value)

    val messageAlertStyle = prefs.messageAlertStyle.catch { error ->
        if (error !is java.io.IOException) throw error
        emit(app.pulse.domain.notify.MessageAlertStyle())
    }.stateIn(viewModelScope, SharingStarted.Eagerly, app.pulse.domain.notify.MessageAlertStyle())
    private val _messageAlertSaveFailed = MutableStateFlow(false)
    val messageAlertSaveFailed = _messageAlertSaveFailed.asStateFlow()
    private fun updateMessageAlert(save: suspend () -> Unit) {
        viewModelScope.launch {
            _messageAlertSaveFailed.value = false
            try { save() }
            catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) { _messageAlertSaveFailed.value = true }
        }
    }
    fun setMessageSoundPack(value: app.pulse.domain.notify.MessageSoundPack) =
        updateMessageAlert { prefs.setMessageSoundPack(value) }
    fun setMessageVibration(value: app.pulse.domain.notify.MessageVibration) =
        updateMessageAlert { prefs.setMessageVibration(value) }
    val chatPhotoQuality=prefs.chatPhotoQuality.stateIn(viewModelScope,SharingStarted.Eagerly,"balanced")
    private val _photoQualityFailed=MutableStateFlow(false)
    val photoQualityFailed=_photoQualityFailed.asStateFlow()
    fun setChatPhotoQuality(value:String){
        viewModelScope.launch{
            _photoQualityFailed.value=false
            try{prefs.setChatPhotoQuality(value)}
            catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
            catch(_:Exception){_photoQualityFailed.value=true}
        }
    }
    val chatPhotoDownload=prefs.chatPhotoDownload.stateIn(viewModelScope,SharingStarted.Eagerly,"any")
    private val _photoDownloadSaveFailed=MutableStateFlow(false)
    val photoDownloadSaveFailed=_photoDownloadSaveFailed.asStateFlow()
    fun setChatPhotoDownload(value:String){
        viewModelScope.launch{
            _photoDownloadSaveFailed.value=false
            try{prefs.setChatPhotoDownload(value)}
            catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
            catch(_:Exception){_photoDownloadSaveFailed.value=true}
        }
    }
    val animationIntensity=prefs.animationIntensity.stateIn(viewModelScope,SharingStarted.Eagerly,"standard")
    private val _motionSaveFailed=MutableStateFlow(false)
    val motionSaveFailed=_motionSaveFailed.asStateFlow()
    fun setAnimationIntensity(value:String){
        if(value !in setOf("standard","gentle","still"))return
        viewModelScope.launch{
            _motionSaveFailed.value=false
            try{prefs.setAnimationIntensity(value)}
            catch(cancelled:kotlinx.coroutines.CancellationException){throw cancelled}
            catch(_:Exception){_motionSaveFailed.value=true}
        }
    }

    fun setUiTheme(value: String) {
        val version = ++appearanceWriteVersion
        _appearanceSaveFailed.value = false
        viewModelScope.launch {
            try {
                prefs.setUiTheme(value)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (version == appearanceWriteVersion) _appearanceSaveFailed.value = true
            }
        }
    }

    /** R4-B item 3 - navigation-style swap; the shell re-reads it live. */
    fun setNavStyle(style: app.pulse.protocol.PulseNavStyle) {
        viewModelScope.launch { prefs.setNavStyle(style) }
    }

    /**
     * R10-a - App lock persistence. The caller (PrivacySection) runs the
     * one-shot confirmation BiometricPrompt BEFORE this lands, so a device
     * without biometrics/screen lock never keeps the flag on.
     *
     * Section 13 item 5 - a DataStore failure keeps the LAST PERSISTED flag
     * (the toggle reverts on its own through the store flow) and surfaces the
     * failure through [appLockWriteError] instead of vanishing into the scope.
     */
    private val _appLockWriteError = MutableStateFlow<String?>(null)
    val appLockWriteError: StateFlow<String?> = _appLockWriteError.asStateFlow()

    fun setAppLockEnabled(value: Boolean) {
        viewModelScope.launch {
            try {
                prefs.setAppLockEnabled(value)
                _appLockWriteError.value = null
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                _appLockWriteError.value = error.message ?: "App lock could not be saved"
            }
        }
    }

    fun clearAppLockWriteError() {
        _appLockWriteError.value = null
    }

    /** Quiet-hours math (verbatim web port) evaluated against the CURRENT inputs. */
    fun isQuietNow(): Boolean = PulseWave8Logic.isQuietHoursNow(
        quietHoursOn.value,
        quietStart.value,
        quietEnd.value,
    )

    // Chat section - Drafts & Outbox manager (fully offline)

    data class DraftRow(val conversationId: String, val title: String, val text: String,
        val snapshot: ComposerManagerDraftSnapshot)

    data class OutboxRow(
        val clientId: String,
        val conversationId: String,
        val title: String,
        val content: String,
        val attempts: Int,
        val failureReason: String? = null,
        val snapshot: app.pulse.domain.model.OutboxEntry,
        val owner: ComposerManagerOwner,
    )

    val drafts: StateFlow<List<DraftRow>> = observeComposerManagerRows(repo) { owner ->
        combine(owner.repository.observeDrafts(), owner.repository.observeConversations()) { drafts, conversations ->
            val titles = conversations.associate { it.id to it.title }
            drafts.filterValues { it.isNotBlank() }.map { (conversationId, text) ->
                DraftRow(conversationId,
                    if (app.pulse.domain.model.isThreadDraftKey(conversationId)) "Thread reply" else titles[conversationId] ?: "Chat",
                    text, owner.draft(conversationId, text))
            }.sortedBy { it.title.lowercase() }
        }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val outbox: StateFlow<List<OutboxRow>> = observeComposerManagerRows(repo) { owner ->
        combine(owner.repository.observeOutbox(), owner.repository.observeConversations()) { rows, conversations ->
            val titles = conversations.associate { it.id to it.title }
            rows.map { entry ->
                OutboxRow(
                    clientId = entry.clientId,
                    conversationId = entry.conversationId,
                    title = titles[entry.conversationId] ?: "Chat",
                    content = entry.content.ifBlank { when (entry.kind) {
                        "image" -> "Photo"; "audio" -> "Voice note"; "file" -> "Document"; else -> "Saved message"
                    } },
                    attempts = entry.attempts,
                    failureReason = entry.failureReason,
                    snapshot = entry,
                    owner = owner,
                )
            }
        }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    fun deleteDraft(row: DraftRow) = deleteDraftSnapshots(listOf(row))

    fun clearDrafts(displayed: List<DraftRow>) = deleteDraftSnapshots(displayed.toList())

    private fun deleteDraftSnapshots(rows: List<DraftRow>) {
        val owner = rows.firstOrNull()?.snapshot?.owner ?: return
        if (!owner.isCurrent(repo)) return
        viewModelScope.launch {
            var changed = 0
            try {
                for (row in rows) {
                    if (!owner.isCurrent(repo)) return@launch
                    if (row.snapshot.clearIfCurrent(repo)) changed++
                }
                if (owner.isCurrent(repo)) _outboxNotice.value = "Cleared $changed draft(s). Changed drafts are kept."
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (error: Exception) { if (owner.isCurrent(repo)) _outboxNotice.value = "Some drafts could not be cleared. Review the remaining saved text." }
        }
    }

    private val _outboxNotice = MutableStateFlow<String?>(null)
    val outboxNotice: StateFlow<String?> = _outboxNotice.asStateFlow()

    private val _composerRecovery = MutableStateFlow<List<ComposerManagerRecoverySnapshot>>(emptyList())
    val composerRecovery = _composerRecovery.asStateFlow()
    private val _composerRecoveryCursor = MutableStateFlow<String?>(null)
    val composerRecoveryCursor = _composerRecoveryCursor.asStateFlow()
    private var recoveryRequest = 0L
    private var recoveryOwner: ComposerManagerOwner? = null
    fun refreshComposerRecovery(more: Boolean = false) {
        val target = repo.boundToCurrentAccount()
        val epoch = target.attachmentSessionKey()
        val owner = ComposerManagerOwner.capture(target)
        if (more && recoveryOwner?.isCurrent(repo) != true) return
        val ticket = ++recoveryRequest
        val after = if (more) _composerRecoveryCursor.value else null
        if (!more) { _composerRecovery.value = emptyList(); _composerRecoveryCursor.value = null; recoveryOwner = null }
        viewModelScope.launch {
            val result = target.composerRecoveryPage(after)
            if (ticket != recoveryRequest || epoch != repo.attachmentSessionKey()) return@launch
            result.onSuccess { page ->
                recoveryOwner = owner
                _composerRecovery.value = (if (more) _composerRecovery.value else emptyList()) + page.items.map { ComposerManagerRecoverySnapshot(owner, it) }
                _composerRecoveryCursor.value = page.nextCursor
            }.onFailure { _outboxNotice.value = it.message ?: "Recovery could not be loaded. No text was discarded." }
        }
    }
    fun recoveryText(row: ComposerManagerRecoverySnapshot): String? =
        row.entry.text.takeIf { row.canAct(repo, _composerRecovery.value) }

    fun recoverComposer(row: ComposerManagerRecoverySnapshot, action: String) {
        val owner = row.owner
        if (!row.canAct(repo, _composerRecovery.value)) return
        val target = owner.repository
        val epoch = owner.sessionKey
        viewModelScope.launch {
            if (!row.canAct(repo, _composerRecovery.value)) return@launch
            val result = target.recoverComposer(row.entry,action)
            if (epoch != repo.attachmentSessionKey()) return@launch
            _outboxNotice.value = result.fold({ if (action == "remove") "Local recovery copy removed; this does not undo server actions." else "Original text retained while the request is reconciled." },{ it.message ?: "Recovery changed. Refresh before trying again." })
            refreshComposerRecovery()
        }
    }

    private val retryingOutbox = mutableSetOf<Pair<String, String>>()
    fun retryOutboxEntry(row: OutboxRow) {
        val owner = row.owner
        if (!owner.isCurrent(repo)) return
        val target = owner.repository
        val epoch = owner.sessionKey ?: return
        val key = epoch to row.clientId
        if (!retryingOutbox.add(key)) return
        viewModelScope.launch {
            try {
                if (!owner.isCurrent(repo)) return@launch
                val result = target.retryOutboxEntry(row.clientId)
                if (!owner.isCurrent(repo)) return@launch
                _outboxNotice.value = result.fold({ "Original message queued for retry" }, { it.message ?: "The saved message could not be retried" })
            } finally { retryingOutbox.remove(key) }
        }
    }

    fun deleteOutboxEntry(row: OutboxRow) = discardOutboxSnapshots(listOf(row))

    fun clearOutbox(displayed: List<OutboxRow>) = discardOutboxSnapshots(displayed.toList())

    private fun discardOutboxSnapshots(rows: List<OutboxRow>) {
        val owner = rows.firstOrNull()?.owner ?: return
        if (!owner.isCurrent(repo)) return
        viewModelScope.launch {
            var changed = 0
            try {
                for (row in rows) {
                    if (!owner.isCurrent(repo)) return@launch
                    if (row.owner.isCurrent(repo) && row.owner.repository.discardOutboxEntryIfUnchanged(row.snapshot)) changed++
                }
                if (owner.isCurrent(repo)) _outboxNotice.value = "Discarded $changed recovery copy/copies. Changed or new messages are kept; an in-flight send may still arrive."
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (error: Exception) { if (owner.isCurrent(repo)) _outboxNotice.value = "Some messages could not be discarded. Review the remaining queue." }
        }
    }

    // Data & Storage - footprint + cleanup

    data class Footprint(
        val databaseBytes: Long? = null,
        val imageCacheBytes: Long? = null,
        val attachmentBytes: Long? = null,
        val imageDiskDisabled: Boolean = false,
        val imageCacheConfigured: Boolean? = null,
        val error: String? = null,
        val imageMemoryBytes: Long? = null,
        val imageMemoryDisabled: Boolean = false,
    ) {
        val totalBytes: Long? get() {
            val db = databaseBytes ?: return null
            val images = imageCacheBytes ?: if (imageDiskDisabled) 0L else return null
            val attachments = attachmentBytes ?: return null
            return db + images + attachments
        }
    }

    enum class ImageCacheClearResult { Cleared, Refilled, Unconfirmed, Unmeasured, NotConfigured }

    private val _footprint = MutableStateFlow(Footprint())
    val footprint: StateFlow<Footprint> = _footprint.asStateFlow()
    val imageCacheClearing = clearingSharedImageCache.asStateFlow()
    val imageCacheGeneration = sharedImageCacheGeneration.asStateFlow()

    fun refreshFootprint() {
        viewModelScope.launch(Dispatchers.IO) {
            imageCacheAccess.withLock {
                // A confirmed clear publishes its own post-clear sample.
                if (!clearingSharedImageCache.value) _footprint.value = measureFootprint()
            }
        }
    }

    private data class ImageUsage(
        val disk: Long?, val memory: Long?, val diskDisabled: Boolean,
        val memoryDisabled: Boolean, val configured: Boolean?,
    )
    private fun imageUsage(): ImageUsage? = runCatching {
        val loader = appContext.imageLoader
        val disk = runCatching { loader.diskCache }
        val memory = runCatching { loader.memoryCache }
        val diskCache = disk.getOrNull()
        val memoryCache = memory.getOrNull()
        ImageUsage(
            disk = runCatching { diskCache?.size }.getOrNull(),
            memory = runCatching { memoryCache?.size?.toLong() }.getOrNull(),
            diskDisabled = disk.isSuccess && diskCache == null,
            memoryDisabled = memory.isSuccess && memoryCache == null,
            configured = if (diskCache != null || memoryCache != null) true
                else if (disk.isSuccess && memory.isSuccess) false else null,
        )
    }.getOrNull()

    private fun measureFootprint(): Footprint {
        val cache = imageUsage()
        val database = runCatching {
            val dir = requireNotNull(appContext.getDatabasePath("pulse.db").parentFile)
            if (!dir.exists()) 0L else (dir.listFiles() ?: throw IOException("Database directory unavailable"))
                .filter { it.isFile && (it.name.startsWith("pulse.db") || it.name.startsWith("pulse-account-")) }
                .sumOf { it.length() }
        }.getOrNull()
        val attachments = runCatching {
            val dir = appContext.filesDir.resolve("attachments")
            if (!dir.exists()) 0L else dir.walkTopDown().onFail { _, error -> throw error }
                .filter { it.isFile }.sumOf { it.length() }
        }.getOrNull()
        return Footprint(
            databaseBytes = database, imageCacheBytes = cache?.disk, attachmentBytes = attachments,
            imageDiskDisabled = cache?.diskDisabled == true, imageCacheConfigured = cache?.configured,
            error = if (database == null || attachments == null || (cache?.disk == null && cache?.diskDisabled != true))
                "Some storage usage could not be measured." else null,
            imageMemoryBytes = cache?.memory, imageMemoryDisabled = cache?.memoryDisabled == true,
        )
    }

    fun clearImageCache(stillAuthorized: () -> Boolean, onCleared: (ImageCacheClearResult) -> Unit) {
        viewModelScope.launch {
            if (!clearingSharedImageCache.compareAndSet(expect = false, update = true)) return@launch
            try {
                val outcome = withContext(Dispatchers.IO) {
                    imageCacheAccess.withLock {
                        currentCoroutineContext().ensureActive()
                        if (!stillAuthorized()) return@withLock null
                        val loader = runCatching { appContext.imageLoader }.getOrNull()
                        val memory = runCatching { loader?.memoryCache }
                        val disk = runCatching { loader?.diskCache }
                        val memoryCache = memory.getOrNull()
                        val diskCache = disk.getOrNull()
                        // Recheck after loader initialization, immediately before touching either cache.
                        currentCoroutineContext().ensureActive()
                        if (!stillAuthorized()) return@withLock null
                        // Use the live cache journals, not the app or attachment directories.
                        val clearedMemory = runCatching { memoryCache?.clear() }.isSuccess
                        val clearedDisk = runCatching { diskCache?.clear() }.isSuccess
                        val remainingMemory = runCatching { memoryCache?.size }.getOrNull()
                        val remainingDisk = runCatching { diskCache?.size }.getOrNull()
                        val measured = measureFootprint()
                        _footprint.value = measured
                        when {
                            loader == null || memory.isFailure || disk.isFailure || !clearedMemory || !clearedDisk -> ImageCacheClearResult.Unconfirmed
                            memoryCache == null && diskCache == null -> ImageCacheClearResult.NotConfigured
                            (remainingMemory ?: 0) > 0 || (remainingDisk ?: 0L) > 0L -> ImageCacheClearResult.Refilled
                            (diskCache != null && remainingDisk == null) ||
                                (memoryCache != null && remainingMemory == null) -> ImageCacheClearResult.Unmeasured
                            else -> ImageCacheClearResult.Cleared
                        }
                    }
                }
                if (outcome != null) onCleared(outcome)
            } finally {
                clearingSharedImageCache.value = false
                sharedImageCacheGeneration.value++
            }
        }
    }

    // Data & Storage - "Your footprint" live tiles (web settings-screen.tsx
    //    :1496-1571) - the SAME repo stats path the user page consumes
    // (GET /api/users/{id}/stats), evaluated for the VIEWER.

    fun refreshFootprintStats() = footprintLoader.refresh(viewerId.value)

    override fun onCleared() {
        footprintLoader.reset()
        networkRegistration?.let { (manager, callback) -> runCatching { manager.unregisterNetworkCallback(callback) } }
        networkRegistration = null
        super.onCleared()
    }

    // Real-time & Voice - live probe (timed real GET)

    data class ProbeState(
        val running: Boolean = false,
        val ok: Boolean? = null,
        val detail: String = "",
        val ms: Long? = null,
    )

    private val _probe = MutableStateFlow(ProbeState())

    val probe: StateFlow<ProbeState> = _probe.asStateFlow()

    /** The configured gateway origin - null/blank = offline-first (honest copy). */
    val gatewayHost: String get() = PulseEndpoints.gatewayHttpUrl

    /** Time a REAL GET /api/users - an honest latency verdict, not a fake ping. */
    fun probeGateway() {
        val origin = PulseEndpoints.gatewayHttpUrl
        if (origin.isBlank()) {
            _probe.value = ProbeState(ok = false, detail = "No gateway configured - Pulse runs offline-first.")
            return
        }
        _probe.value = ProbeState(running = true)
        viewModelScope.launch {
            val started = System.currentTimeMillis()
            val result = withContext(Dispatchers.IO) {
                try {
                    val conn = URL("$origin/api/users").openConnection() as java.net.HttpURLConnection
                    conn.connectTimeout = 5_000
                    conn.readTimeout = 5_000
                    conn.setRequestProperty("User-Agent", "Pulse-Probe/1 (Android)")
                    val code = conn.responseCode
                    conn.disconnect()
                    if (code in 200..299) Result.success(code) else Result.failure(IOException("HTTP $code"))
                } catch (e: Exception) {
                    Result.failure(e)
                }
            }
            val ms = System.currentTimeMillis() - started
            result.fold(
                onSuccess = { _probe.value = ProbeState(ok = true, detail = "GET /api/users answered", ms = ms) },
                onFailure = { _probe.value = ProbeState(ok = false, detail = it.message ?: "unreachable", ms = ms) },
            )
        }
    }
}
