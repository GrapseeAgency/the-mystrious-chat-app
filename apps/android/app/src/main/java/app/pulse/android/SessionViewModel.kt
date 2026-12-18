package app.pulse.android

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import app.pulse.core.PulseEndpoints
import app.pulse.data.local.SecureSessionStore
import app.pulse.data.local.SessionTokenStore
import app.pulse.data.local.SessionVault
import app.pulse.android.push.PulsePush
import app.pulse.data.remote.ManifestEndpoints
import app.pulse.domain.repository.PulsePrefsStore
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.PulseJson
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch

internal data class DemoIdentity(val id: String, val name: String, val color: String)

/** Device-session state: viewer identity + appearance prefs (DataStore-backed). */
@HiltViewModel
class SessionViewModel @Inject constructor(
    private val prefs: PulsePrefsStore,
    private val repo: PulseRepository,
    private val secureSessionStore: SecureSessionStore,
    private val sessionTokenStore: SessionTokenStore,
    private val manifestEndpoints: ManifestEndpoints,
    @ApplicationContext private val appContext: Context,
) : ViewModel() {

    private val _bootstrapped = MutableStateFlow(false)

    private val _startupError = MutableStateFlow<String?>(null)
    val startupError: StateFlow<String?> = _startupError.asStateFlow()

    fun retryHydration() {
        viewModelScope.launch {
            _startupError.value = null
            try {
                val userBase = prefs.serverBase.first()
                if (OfflineDemoMode.enabled) PulseEndpoints.applyBase(null)
                else if (!userBase.isNullOrBlank()) PulseEndpoints.applyBase(userBase)
                else manifestEndpoints.applyPersisted()
                sessionTokenStore.load()
                secureSessionStore.load()?.let { vaultJson ->
                    val vault = PulseJson.decodeFromString(SessionVault.serializer(), vaultJson)
                    if (vault.viewerId != null && prefs.viewerId.first() == null) {
                        prefs.setViewer(vault.viewerId, vault.viewerName, vault.viewerColor)
                    }
                }
                // Never expose the shell after a failed credential/storage read.
                prefs.viewerId.first()
                _bootstrapped.value = true
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                _startupError.value = "Could not open local account storage. Retry without clearing your saved messages."
            }
        }
    }

    private val _sessionNotice = MutableStateFlow<String?>(null)
    private var signingOut = false

    /** One-shot honest notice when the session token was rejected (401 / join:error). */
    val sessionNotice: StateFlow<String?> = _sessionNotice.asStateFlow()

    val viewerId: StateFlow<String?> = prefs.viewerId
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    /**
     * True only after endpoint, credential, and identity storage hydration.
     * Storage errors leave the shell gated with an explicit retry action.
     */
    val hydrated: StateFlow<Boolean> = _bootstrapped.asStateFlow()

    val viewerName: StateFlow<String?> = prefs.viewerName
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    val viewerColor: StateFlow<String?> = prefs.viewerColor
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    val fxMode: StateFlow<String> = prefs.fxMode
        .stateIn(viewModelScope, SharingStarted.Eagerly, "aurora")

    val darkOverride: StateFlow<String> = prefs.darkOverride
        .stateIn(viewModelScope, SharingStarted.Eagerly, "system")

    /** R2-C item 3 - design language (web pulse.uiTheme.v2 value string). */
    val uiTheme: StateFlow<String> = prefs.uiTheme
        .stateIn(viewModelScope, SharingStarted.Eagerly, "glass")

    /** R4-B item 3 - navigation architecture (web pulse.navStyle.v2 parity). */
    val navStyle: StateFlow<app.pulse.protocol.PulseNavStyle> = prefs.navStyle
        .stateIn(viewModelScope, SharingStarted.Eagerly, app.pulse.protocol.PulseNavStyle.CAPSULE)

    val reducedMotion: StateFlow<Boolean> = prefs.reducedMotion
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    val serverBase: StateFlow<String?> = prefs.serverBase
        .stateIn(viewModelScope, SharingStarted.Eagerly, null)

    init {
        retryHydration()
        // Authentication failure is not permission to reclaim an identity by name.
        viewModelScope.launch {
            sessionTokenStore.invalidated.collect { invalid ->
                if (invalid) {
                    val owner = repo.viewerId ?: viewerId.value
                    val gateway = PulseEndpoints.gatewayHttpUrl
                    repo.stop()
                    PulsePush.signOut()
                    if (owner != null) retireDeviceAlerts(owner, gateway)
                    OutboxWorker.cancel(appContext)
                    if (!signingOut) _sessionNotice.value = "Session expired. Pending messages are kept; sign in again to synchronize."
                }
            }
        }
        // Observe both durable queues across hydration and account changes.
        // Empty-to-pending edges append work without cancelling a running delivery.
        viewModelScope.launch {
            kotlinx.coroutines.flow.combine(
                repo.observeOutbox(), repo.observePendingReads(), repo.observePendingSaved(),
                repo.observePendingComposer(), sessionTokenStore.invalidated,
            ) { entries, reads, saved, composer, rejected ->
                !rejected && (composer || saved || reads || entries.any { it.failureReason == null })
            }.distinctUntilChanged().collect { pending ->
                if (pending && !sessionTokenStore.invalidated.value) OutboxWorker.enqueue(appContext)
            }
        }
    }

    /** A profile acknowledgement is not an identity switch. Keep the token, socket
     * and pending outbox intact; only adopt fields that this write actually changed. */
    fun adoptProfileMetadata(ownerId: String, expectedSession: String?, name: String?, color: String?) {
        if (expectedSession == null || (name == null && color == null)) return
        val bound = repo.boundToCurrentAccount()
        fun current() = bound.viewerId == ownerId && bound.attachmentSessionKey() == expectedSession
        if (!current()) return
        viewModelScope.launch {
            try {
                prefs.updateViewerMetadata(ownerId, name, color, ::current)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                if (current()) _sessionNotice.value = "Profile saved. This device's name/color cache could not be refreshed."
            }
        }
    }

    /** Settings work belongs to the original session, not a detached UI scope.
     * Inspect the repository Result; local persistence is not a server receipt. */
    fun updateServerPreferences(ownerId: String, expectedSession: String?, patch: app.pulse.protocol.WirePulsePrefs) =
        submitServerPreferences(ownerId, expectedSession) { it.updatePulsePrefs(patch) }

    fun retryServerPreferences(ownerId: String, expectedSession: String?) =
        submitServerPreferences(ownerId, expectedSession) { it.retryPendingSettings() }

    private fun submitServerPreferences(ownerId: String, expectedSession: String?, operation: suspend (PulseRepository) -> Result<Unit>) {
        if (expectedSession == null) return
        val target = repo.boundToCurrentAccount()
        fun current() = target.viewerId == ownerId && target.attachmentSessionKey() == expectedSession
        if (!current()) return
        viewModelScope.launch {
            try {
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current()) return@launch
                operation(target).getOrThrow()
            } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) {
                if (current()) _sessionNotice.value = "Settings were not confirmed. Review Settings and use Retry."
            }
        }
    }

    private val _demoOpening = MutableStateFlow(false)
    internal val demoOpening = _demoOpening.asStateFlow()
    private val _demoOpenError = MutableStateFlow<String?>(null)
    internal val demoOpenError = _demoOpenError.asStateFlow()

    internal fun enterOfflineDemo() {
        if (!OfflineDemoMode.enabled || !hydrated.value || _demoOpening.value || viewerId.value != null) return
        _demoOpening.value = true
        _demoOpenError.value = null
        viewModelScope.launch {
            try {
                if (prefs.viewerId.first() != null) return@launch
                val person = OfflineDemoMode.prepare(appContext)
                if (BuildConfig.PULSE_REFERENCE_QA) {
                    // In the opt-in, INTERNET-less demo package only. Install a
                    // synthetic local identity before the mirror keys; otherwise
                    // first draft-worker endpoint lookup migrates away those keys.
                    // Refuse any occupied vault, including an unreadable one.
                    check(secureSessionStore.saveIfUnclaimed(PulseJson.encodeToString(SessionVault.serializer(),
                        SessionVault(viewerId = person.id, viewerName = person.name, viewerColor = person.color))))
                }
                sessionTokenStore.clear()
                PulseEndpoints.applyBase(null)
                prefs.setServerBase(null)
                prefs.setViewer(person.id, person.name, person.color)
                repo.start(person.id)
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (_: Exception) {
                _demoOpenError.value = "Could not open the offline demo. Try again."
            } finally {
                _demoOpening.value = false
            }
        }
    }

    fun chooseViewer(id: String, name: String, color: String? = null) {
        viewModelScope.launch {
            // Identity switch - the old identity's credential must not ride along.
            runCatching { repo.clearSessionToken() }
            prefs.setViewer(id, name, color)
            saveVaultIdentity(id, name, null, color)
            repo.start(id)
            // Account switch rebinds the device push registration to the new
            // identity (the registry row upserts by token: same device, new
            // user - the old account stops receiving on this device).
            PulsePush.syncRegistration(repo)
        }
    }

    /** Explicit sign-out: try the exact server credential before clearing this
     * device. No bearer is kept around as an offline retirement job. */
    fun signOutCurrent() = retireViewer(tryRemote = true)

    /** A confirmed-invalid credential needs only local cleanup. */
    fun forgetViewer() = retireViewer(tryRemote = false)

    private fun retireViewer(tryRemote: Boolean) {
        if (signingOut) return
        val owner = viewerId.value ?: return
        val gateway = PulseEndpoints.gatewayHttpUrl.trimEnd('/')
        val token = sessionTokenStore.cached
        val reviewed = if (tryRemote) repo.boundAccountSecurity() else null
        signingOut = true
        viewModelScope.launch {
            try {
                val confirmed = if (reviewed != null && reviewed.viewerId == owner && !token.isNullOrBlank())
                    kotlinx.coroutines.withTimeoutOrNull(2_500L) { reviewed.revokeCurrentSignIn().isSuccess } == true
                else false
                if (prefs.viewerId.first() != owner || PulseEndpoints.gatewayHttpUrl.trimEnd('/') != gateway ||
                    sessionTokenStore.cached != token) return@launch
                repo.stop()
                OutboxWorker.cancel(appContext)
                if (!sessionTokenStore.forgetIdentity(owner, token)) return@launch
                // The signed logout unbinds server push. A failed/offline
                // logout must not use an unscoped retry with a mutable gateway.
                PulsePush.signOut()
                retireDeviceAlerts(owner, gateway)
                _sessionNotice.value = if (tryRemote && !confirmed && !token.isNullOrBlank())
                    "Signed out on this device. Server sign-out wasn't confirmed." else null
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) {
                _sessionNotice.value = "Sign-out could not clear this device's saved sign-in. Please retry."
            } finally {
                signingOut = false
            }
        }
    }

    private fun retireDeviceAlerts(owner: String, gateway: String) {
        val cutoff = System.currentTimeMillis()
        app.pulse.android.push.PulseMessageNotifications.retireDelivered(appContext, owner, gateway, cutoff)
        app.pulse.feature.calls.CallRingNotifier.retireDelivered(appContext, owner, gateway, cutoff)
    }

    fun bootstrap(viewerId: String?) {
        if (viewerId == null) repo.stop() else {
            repo.start(viewerId)
            // Every UI boot binds the stored FCM token to the signed-in
            // identity: a token stored "pending identity" (process death, cold
            // FCM delivery before login) registers as soon as the viewer exists.
            PulsePush.syncRegistration(repo)
        }
    }

    /** Point REST + realtime at a user-provided origin (null = go offline). */
    fun setServerBase(value: String?) {
        if (OfflineDemoMode.enabled) {
            _sessionNotice.value = "The offline demo cannot connect to a server."
            return
        }
        val previousGateway = PulseEndpoints.gatewayHttpUrl
        if (value.orEmpty().trimEnd('/') == previousGateway.trimEnd('/')) return
        val previousOwner = repo.viewerId ?: viewerId.value
        _bootstrapped.value = false
        repo.stop()
        OutboxWorker.cancel(appContext)
        PulsePush.signOut()
        PulseEndpoints.applyBase(value)
        if (previousOwner != null) retireDeviceAlerts(previousOwner, previousGateway)
        viewModelScope.launch {
            prefs.setServerBase(value)
            // A new server must never inherit the previous server's token.
            sessionTokenStore.clear()
            prefs.setViewer(null, null)
            secureSessionStore.delete()
            retryHydration()
        }
    }

    /** Header theme toggle - cycles system → light → dark (web ThemeToggleButton). */
    fun setDarkOverride(value: String) {
        viewModelScope.launch { prefs.setDarkOverride(value) }
    }

    // R71 - device-local settings passthroughs (web pulse.settings.v1 parity):
    // the Settings screen binds these directly, exactly like the web binds
    // pulseSettingsStore. The DataStore stays the single source of truth.

    /** Haptic feedback master toggle (web hapticsOn, default true). */
    val hapticsOn: StateFlow<Boolean> = prefs.hapticsOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, true)

    /** Device-local master ding gate (web soundOn, default true). */
    val soundOn: StateFlow<Boolean> = prefs.soundOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, true)

    /** Quiet hours window (web quietHoursOn/Start/End, defaults 22:00-07:00). */
    val quietHoursOn: StateFlow<Boolean> = prefs.quietHoursOn
        .stateIn(viewModelScope, SharingStarted.Eagerly, false)

    val quietStart: StateFlow<String> = prefs.quietStart
        .stateIn(viewModelScope, SharingStarted.Eagerly, "22:00")

    val quietEnd: StateFlow<String> = prefs.quietEnd
        .stateIn(viewModelScope, SharingStarted.Eagerly, "07:00")

    /** Telegram-style folder filter on the chats list (web listFilter). */
    val chatsListFilter: StateFlow<String> = prefs.chatsListFilter
        .stateIn(viewModelScope, SharingStarted.Eagerly, "all")

    fun setHapticsOn(value: Boolean) {
        viewModelScope.launch { prefs.setHapticsOn(value) }
    }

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

    fun setChatsListFilter(value: String) {
        viewModelScope.launch { prefs.setChatsListFilter(value) }
    }

    /** Design-language selection (web pulse.uiTheme.v2 value string). */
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

    /** Navigation architecture selection (web pulse.navStyle.v2). */
    fun setNavStyle(value: app.pulse.protocol.PulseNavStyle) {
        viewModelScope.launch { prefs.setNavStyle(value) }
    }

    fun cycleDarkOverride() {
        val next = when (darkOverride.value) {
            "system" -> "light"
            "light" -> "dark"
            else -> "system"
        }
        setDarkOverride(next)
    }

    /** Vault write - viewer identity only; endpoint override fields stay untouched. */
    private suspend fun saveVaultIdentity(id: String, name: String, username: String?, color: String?) {
        runCatching {
            val current = secureSessionStore.load()
                ?.let { runCatching { PulseJson.decodeFromString(SessionVault.serializer(), it) }.getOrNull() }
                ?: SessionVault()
            secureSessionStore.save(
                PulseJson.encodeToString(
                    SessionVault.serializer(),
                    current.copy(
                        viewerId = id,
                        viewerName = name,
                        viewerUsername = username,
                        viewerColor = color,
                    ),
                ),
            )
        }
    }
}
