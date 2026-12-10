package app.pulse.data.local

import android.content.Context
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.floatPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import app.pulse.domain.repository.PulsePrefsStore
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map

/**
 * Section 13 item 5 - a protection write that did not persist must never look
 * persisted. Thrown by [PulsePrefsStoreImpl.setAppLockEnabled] when the
 * DataStore commit fails; callers surface it honestly instead of swallowing.
 */
class AppLockNotPersistedException(message: String, cause: Throwable?) : IllegalStateException(message, cause)

/** Shared DataStore instance - prefs + the SecureSessionStore vault live in one file. */
internal val Context.pulsePrefs by preferencesDataStore(name = "pulse.prefs")

/**
 * DataStore-backed prefs - the single source of device-side settings
 * (viewer identity, ambient FX mode, dark override, reduced motion).
 * Note: the DataStore instance is shared with [SecureSessionStore] (the
 * encrypted "session.vault" key lives in this same file).
 */
@Singleton
class PulsePrefsStoreImpl internal constructor(
    private val storage: androidx.datastore.core.DataStore<androidx.datastore.preferences.core.Preferences>,
    /** R2-C - the rich prefs store (ui-theme / spotlight / whiteboard draft). */
    private val localStore: app.pulse.data.local.PulsePrefsLocalStore,
) : PulsePrefsStore {
    @Inject constructor(@ApplicationContext context: Context, localStore: PulsePrefsLocalStore) : this(context.pulsePrefs, localStore)

    private object Keys {
        val VIEWER_ID = stringPreferencesKey("viewer.id")
        val VIEWER_NAME = stringPreferencesKey("viewer.name")
        val VIEWER_COLOR = stringPreferencesKey("viewer.color")
        val FX_MODE = stringPreferencesKey("fx.ambientMode")
        val DARK = stringPreferencesKey("ui.darkOverride")
        val REDUCED = booleanPreferencesKey("ui.reducedMotion")
        val INTENSITY = stringPreferencesKey("ui.animationIntensity")
        val TEXT_SIZE_FLOOR=stringPreferencesKey("ui.textSizeFloor")
        val RAISED_CONTRAST=booleanPreferencesKey("ui.raisedContrast")
        val CHAT_PHOTOS = stringPreferencesKey("chat.photoDownload")
        val MESSAGE_SOUND_PACK = stringPreferencesKey("notifications.messageSoundPack")
        val MESSAGE_VIBRATION = stringPreferencesKey("notifications.messageVibration")
        val CHAT_PHOTO_QUALITY=stringPreferencesKey("chat.photoQuality")
        val CHATS_FILTER = stringPreferencesKey("chats.listFilter")
        val SERVER_BASE = stringPreferencesKey("net.serverBase")
        val VOICE_RATE = floatPreferencesKey("voice.rate")
        /** Web parity key: pulse-voice-captions (live-caption toggle for voice rooms). */
        val VOICE_CAPTIONS = booleanPreferencesKey("voice.captions")
        // Wave 8 - LOCAL settings (web pulse.settings.v1 parity)
        val HAPTICS_ON = booleanPreferencesKey("pulse.settings.hapticsOn")
        /** R14 - device-local master ding gate (web soundOn, default true). */
        val SOUND_ON = booleanPreferencesKey("pulse.settings.soundOn")
        val QUIET_HOURS_ON = booleanPreferencesKey("pulse.settings.quietHoursOn")
        val QUIET_START = stringPreferencesKey("pulse.settings.quietStart")
        val QUIET_END = stringPreferencesKey("pulse.settings.quietEnd")
        // R10-a - biometric App lock (device-local; never rides the server blob).
        val APP_LOCK_ON = booleanPreferencesKey("pulse.settings.appLockOn")
    }

    override val viewerId: Flow<String?> = storage.data.map { it[Keys.VIEWER_ID] }
    override val viewerName: Flow<String?> = storage.data.map { it[Keys.VIEWER_NAME] }
    override val viewerColor: Flow<String?> = storage.data.map { it[Keys.VIEWER_COLOR] }
    override val fxMode: Flow<String> = storage.data.map { it[Keys.FX_MODE] ?: "aurora" }
    override val darkOverride: Flow<String> = storage.data.map { it[Keys.DARK] ?: "system" }
    override val reducedMotion: Flow<Boolean> = storage.data.map { it[Keys.REDUCED] ?: false }
    override val raisedContrast:Flow<Boolean> = storage.observeResilient(initial=false){it[Keys.RAISED_CONTRAST] ?: false}
    override suspend fun setRaisedContrast(value:Boolean){storage.edit{it[Keys.RAISED_CONTRAST]=value}}
    override val textSizeFloor:Flow<String> = storage.observeResilient(initial="system"){
        it[Keys.TEXT_SIZE_FLOOR]?.takeIf{value->value in setOf("system","larger","largest")} ?: "system"
    }
    override suspend fun setTextSizeFloor(value:String){
        require(value in setOf("system","larger","largest"))
        storage.edit{it[Keys.TEXT_SIZE_FLOOR]=value}
    }
    private fun backupValues(current: androidx.datastore.preferences.core.Preferences): app.pulse.domain.settings.DevicePreferenceBackup =
        app.pulse.domain.settings.DevicePreferenceBackup(
            motion = current[Keys.INTENSITY] ?: "standard",
            textSize = current[Keys.TEXT_SIZE_FLOOR] ?: "system",
            contrast = current[Keys.RAISED_CONTRAST] ?: false,
            photoDownload = current[Keys.CHAT_PHOTOS] ?: "any",
            photoQuality = current[Keys.CHAT_PHOTO_QUALITY] ?: "balanced",
        ).validated()

    override suspend fun readDevicePreferenceBackup(): app.pulse.domain.settings.DevicePreferenceBackup =
        backupValues(storage.data.first())

    override suspend fun restoreDevicePreferenceBackup(
        owner: String,
        expected: app.pulse.domain.settings.DevicePreferenceBackup,
        value: app.pulse.domain.settings.DevicePreferenceBackup,
    ): Boolean {
        value.validated()
        var applied = false
        storage.edit {
            if (owner.isBlank() || it[Keys.VIEWER_ID] != owner || backupValues(it) != expected) return@edit
            if (expected.motion != value.motion) it[Keys.INTENSITY] = value.motion
            if (expected.textSize != value.textSize) it[Keys.TEXT_SIZE_FLOOR] = value.textSize
            if (expected.contrast != value.contrast) it[Keys.RAISED_CONTRAST] = value.contrast
            if (expected.photoDownload != value.photoDownload) it[Keys.CHAT_PHOTOS] = value.photoDownload
            if (expected.photoQuality != value.photoQuality) it[Keys.CHAT_PHOTO_QUALITY] = value.photoQuality
            applied = true
        }
        return applied
    }
    override val messageAlertStyle: Flow<app.pulse.domain.notify.MessageAlertStyle> = storage.data.map {
        app.pulse.domain.notify.MessageAlertStyle(
            app.pulse.domain.notify.MessageSoundPack.read(it[Keys.MESSAGE_SOUND_PACK]),
            app.pulse.domain.notify.MessageVibration.read(it[Keys.MESSAGE_VIBRATION]),
        )
    }
    override suspend fun setMessageSoundPack(value: app.pulse.domain.notify.MessageSoundPack) {
        storage.edit { it[Keys.MESSAGE_SOUND_PACK] = value.id }
    }
    override suspend fun setMessageVibration(value: app.pulse.domain.notify.MessageVibration) {
        storage.edit { it[Keys.MESSAGE_VIBRATION] = value.id }
    }
    override val chatPhotoQuality:Flow<String> = storage.observeResilient(initial="balanced"){
        it[Keys.CHAT_PHOTO_QUALITY]?.takeIf{value->value in setOf("saver","balanced","detail")} ?: "balanced"
    }
    override suspend fun setChatPhotoQuality(value:String){
        require(value in setOf("saver","balanced","detail"))
        storage.edit{it[Keys.CHAT_PHOTO_QUALITY]=value}
    }
    override val chatPhotoDownload:Flow<String> = storage.observeResilient(initial="any"){
        it[Keys.CHAT_PHOTOS]?.takeIf{value->value in setOf("any","unmetered","manual")} ?: "any"
    }
    override suspend fun setChatPhotoDownload(value:String){
        require(value in setOf("any","unmetered","manual"))
        storage.edit{it[Keys.CHAT_PHOTOS]=value}
    }
    override val animationIntensity:Flow<String> = storage.observeResilient(initial="standard") {
        it[Keys.INTENSITY]?.takeIf{value->value in setOf("standard","gentle","still")} ?: "standard"
    }
    override suspend fun setAnimationIntensity(value:String) {
        require(value in setOf("standard","gentle","still"))
        storage.edit{it[Keys.INTENSITY]=value}
    }
    override val chatsListFilter: Flow<String> = storage.data.map { it[Keys.CHATS_FILTER] ?: "all" }
    override val serverBase: Flow<String?> = storage.data.map { it[Keys.SERVER_BASE]?.takeIf { v -> v.isNotBlank() } }
    override val voiceRate: Flow<Float> = storage.data.map { it[Keys.VOICE_RATE] ?: 1f }
    override val voiceCaptions: Flow<Boolean> = storage.data.map { it[Keys.VOICE_CAPTIONS] ?: false }

    // Wave 8 - local-only settings: web defaults off/22:00/07:00, haptics true.
    override val hapticsOn: Flow<Boolean> = storage.data.map { it[Keys.HAPTICS_ON] ?: true }

    // R14 - the device ding master (web pulse-settings.ts soundOn: default true).
    override val soundOn: Flow<Boolean> = storage.data.map { it[Keys.SOUND_ON] ?: true }

    override val quietHoursOn: Flow<Boolean> = storage.data.map { it[Keys.QUIET_HOURS_ON] ?: false }
    override val quietStart: Flow<String> = storage.data.map { it[Keys.QUIET_START] ?: "22:00" }
    override val quietEnd: Flow<String> = storage.data.map { it[Keys.QUIET_END] ?: "07:00" }
    override val quietWindow: Flow<Triple<Boolean, String, String>> = storage.data.map {
        Triple(it[Keys.QUIET_HOURS_ON] ?: false, it[Keys.QUIET_START] ?: "22:00", it[Keys.QUIET_END] ?: "07:00")
    }

    // R10-a - App lock defaults OFF (an honest opt-in; enabling runs one
    // confirmation BiometricPrompt in Settings).
    override val appLockEnabled: Flow<Boolean> = storage.data.map { it[Keys.APP_LOCK_ON] ?: false }

    override suspend fun setHapticsOn(value: Boolean) {
        storage.edit { it[Keys.HAPTICS_ON] = value }
    }

    override suspend fun setSoundOn(value: Boolean) {
        storage.edit { it[Keys.SOUND_ON] = value }
    }

    override suspend fun setQuietHoursOn(value: Boolean) {
        storage.edit { it[Keys.QUIET_HOURS_ON] = value }
    }

    override suspend fun setQuietStart(value: String) {
        storage.edit { it[Keys.QUIET_START] = value }
    }

    override suspend fun setQuietEnd(value: String) {
        storage.edit { it[Keys.QUIET_END] = value }
    }

    override suspend fun setAppLockEnabled(value: Boolean) {
        // Section 13 item 5 - protection writes never half-land: DataStore.edit
        // either commits the new flag or leaves the LAST PERSISTED value intact,
        // so the appLockEnabled flow (and every in-memory toggle derived from
        // it) automatically reverts to the persisted truth on failure. The
        // failure itself is rethrown honestly - the settings UI must never show
        // a lock icon for a lock that is not persisted.
        try {
            storage.edit { it[Keys.APP_LOCK_ON] = value }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            throw AppLockNotPersistedException(
                "App lock could not be saved on this device" +
                    (if (value) " - it is NOT enabled" else " - it may still be on"),
                error,
            )
        }
    }

    override suspend fun setViewer(id: String?, name: String?, color: String?) {
        storage.edit { p ->
            if (id == null) {
                p.remove(Keys.VIEWER_ID)
                p.remove(Keys.VIEWER_NAME)
                p.remove(Keys.VIEWER_COLOR)
            } else {
                p[Keys.VIEWER_ID] = id
                if (name != null) p[Keys.VIEWER_NAME] = name else p.remove(Keys.VIEWER_NAME)
                if (color != null) p[Keys.VIEWER_COLOR] = color else p.remove(Keys.VIEWER_COLOR)
            }
        }
    }

    override suspend fun updateViewerMetadata(ownerId: String, name: String?, color: String?, isCurrent: () -> Boolean): Boolean {
        var updated = false
        storage.edit { p ->
            // Checking before edit() is insufficient: an identity/session can change
            // while this write waits for an earlier DataStore transaction.
            if (ownerId.isBlank() || p[Keys.VIEWER_ID] != ownerId || !isCurrent()) return@edit
            if (name != null) p[Keys.VIEWER_NAME] = name
            if (color != null) p[Keys.VIEWER_COLOR] = color
            updated = true
        }
        return updated
    }

    override suspend fun setFxMode(mode: String) {
        storage.edit { it[Keys.FX_MODE] = mode }
    }

    override suspend fun setDarkOverride(value: String) {
        storage.edit { it[Keys.DARK] = value }
    }

    override suspend fun setReducedMotion(value: Boolean) {
        storage.edit { it[Keys.REDUCED] = value }
    }

    override suspend fun setChatsListFilter(value: String) {
        storage.edit { it[Keys.CHATS_FILTER] = value }
    }

    override suspend fun setVoiceRate(value: Float) {
        storage.edit { it[Keys.VOICE_RATE] = value }
    }

    override suspend fun setVoiceCaptions(value: Boolean) {
        storage.edit { it[Keys.VOICE_CAPTIONS] = value }
    }

    override suspend fun setServerBase(value: String?) {
        storage.edit { p ->
            val clean = value?.trim()?.trimEnd('/')?.takeIf { v -> v.isNotBlank() }
            if (clean == null) p.remove(Keys.SERVER_BASE) else p[Keys.SERVER_BASE] = clean
        }
    }

    // R2-C - design language + spotlight + whiteboard draft (delegated
    // to the rich PulsePrefsLocalStore, which owns the web-parity keys)

    override val uiTheme: Flow<String> = localStore.uiTheme
    override suspend fun setUiTheme(id: String) = localStore.setUiTheme(id)

    // R4-B item 3 - navigation style (web pulse.navStyle.v2 key, delegated).
    override val navStyle: Flow<app.pulse.protocol.PulseNavStyle> = localStore.navStyle
    override suspend fun setNavStyle(style: app.pulse.protocol.PulseNavStyle) = localStore.setNavStyle(style)

    override val spotlightRecents: Flow<List<String>> = localStore.spotlightRecents
    override suspend fun pushSpotlightRecent(query: String) = localStore.pushSpotlightRecent(query)
    override suspend fun clearSpotlightRecents() = localStore.clearSpotlightRecents()

    override suspend fun whiteboardDraft(conversationId: String) = localStore.whiteboardDraft(conversationId)
    override suspend fun appendWhiteboardDraft(conversationId: String, stroke: app.pulse.protocol.WhiteboardStrokePostDto) =
        localStore.appendWhiteboardDraft(conversationId, stroke)
    override suspend fun dropFirstWhiteboardDraft(conversationId: String, count: Int) =
        localStore.dropFirstWhiteboardDraft(conversationId, count)
    override suspend fun dropLastWhiteboardDraft(conversationId: String) =
        localStore.dropLastWhiteboardDraft(conversationId)
    override suspend fun replaceAllWhiteboardDraft(conversationId: String, strokes: List<app.pulse.protocol.WhiteboardStrokePostDto>) =
        localStore.replaceAllWhiteboardDraft(conversationId, strokes)
    override suspend fun clearWhiteboardDraft(conversationId: String) =
        localStore.clearWhiteboardDraft(conversationId)
}
