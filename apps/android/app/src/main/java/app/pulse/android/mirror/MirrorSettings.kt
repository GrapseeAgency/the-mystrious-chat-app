package app.pulse.android.mirror

import app.pulse.ui.appearanceDetail
import app.pulse.ui.VoiceAccessSettings
import app.pulse.ui.media.ChatLocationPrivacy
import app.pulse.domain.notify.MessageAlertStyle
import app.pulse.domain.notify.MessageSoundPack
import app.pulse.domain.notify.MessageVibration
import app.pulse.domain.notify.PreviewAlertHook
import app.pulse.ui.media.MagicGestureSensitivity
import app.pulse.ui.media.MagicGestureDeviceSettings
import android.content.Context
import android.content.Intent
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioTrack
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.provider.Settings
import android.widget.Toast
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.LocalTextStyle
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.DisposableEffect
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.layout.MeasurePolicy
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.constrainHeight
import androidx.compose.ui.unit.constrainWidth
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import app.pulse.domain.model.BlockedAccount
import app.pulse.domain.model.UserStats
import app.pulse.domain.repository.PulseRepository
import app.pulse.domain.push.PulsePushStatus
import app.pulse.protocol.PulseNavStyle
import app.pulse.protocol.WirePulsePrefs
import app.pulse.android.SessionViewModel
import app.pulse.ui.PulseUiTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.flow.collect
import kotlinx.coroutines.flow.takeWhile
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay

/**
 * R71 - the web SettingsScreen (settings-screen.tsx, R26-c) as a native
 * full-screen overlay. Root = compact grouped section list with LIVE hints;
 * every section opens a sub-page with the glass sub-header. Every control
 * binds to the same real state the web binds to:
 *   - Server-synced prefs (PATCH /api/settings via updatePulsePrefs):
 *     bubble corners, density, wallpaper, notification gates, privacy trio,
 *     reduced motion, fx.webglMode.
 *   - Device-side settings (DataStore, web localStorage parity): incoming
 *     sound, haptics, quiet hours window, chats list filter, UI language,
 *     navigation style, color mode (dark override).
 *   - Live data: user stats footprint (GET /api/users/:id/stats), blocked
 *     accounts (GET/DELETE /api/users/:id/block), realtime socket state,
 *     drafts + offline outbox counts, FCM push arming snapshot.
 * Zero mock numbers, zero dead rows.
 */

private val SETTINGS_VERSION: String get() = app.pulse.android.BuildConfig.VERSION_NAME
private const val GITHUB_URL = "https://github.com/GrapseeAgency/the-mystrious-chat-app"

internal fun reviewedSettingsSectionId(saved: List<String>, owner: String): String? =
    saved.takeIf { owner.isNotBlank() && it.size == 2 && it[0] == owner }?.get(1)

private enum class SettingsSection(val label: String, val glyph: String) {
    Account("Account", "PUserCircle"),
    Appearance("Appearance", "PPalette"),
    Chat("Chat", "PChatCenteredDots"),
    Notifications("Notifications", "PBellRinging"),
    Privacy("Privacy & Security", "PShieldCheck"),
    Connections("Connections", "PContacts"),
    Realtime("Real-time & Voice", "PBroadcast"),
    Accessibility("Accessibility", "PPersonArmsSpread"),
    Data("Data & Storage", "PDatabase"),
    Recovery("Drafts & outbox", "PDatabase"),
    Support("Support", "PInfoLine"),
    About("About", "PInfoLine"),
}

/** Resolved pref values with the web DEFAULT_PREFERENCES fallbacks. */
private data class ResolvedPrefs(
    val bubbleRadius: String,
    val density: String,
    val wallpaper: String,
    val notifPreviews: Boolean,
    val notifSound: Boolean,
    val notifVibrate: Boolean,
    val lastSeenVisible: Boolean,
    val presenceMode:String,
    val storyViewReceipts:Boolean,
    val readReceipts: Boolean,
    val typingVisible: Boolean,
    val reducedMotion: Boolean,
    val allowWhisperline: Boolean,
    val fxWebglMode: String,
)

private fun WirePulsePrefs.resolvedOrDefaults(): ResolvedPrefs = ResolvedPrefs(
    bubbleRadius = bubbleRadius ?: "lg",
    density = density ?: "cozy",
    wallpaper = wallpaper ?: "none",
    notifPreviews = notifPreviews == true,
    notifSound = notifSound ?: true,
    notifVibrate = notifVibrate ?: false,
    lastSeenVisible = lastSeenVisible == true,
    presenceMode = presenceMode ?: "invisible",
    storyViewReceipts=storyViewReceipts==true,
    readReceipts = readReceipts == true,
    typingVisible = typingVisible == true,
    reducedMotion = reducedMotion ?: false,
    allowWhisperline = allowWhisperline ?: true,
    fxWebglMode = fxWebglMode ?: "off",
)

/** Two-note incoming ding (web playIncomingPing, WebAudio parity - zero assets). */
internal object MirrorPing {
    fun play(context: Context, soundOn: Boolean, haptics: Boolean) {
        if (haptics) {
            runCatching {
                val vibrator: Vibrator = if (Build.VERSION.SDK_INT >= 31) {
                    val vm = context.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager
                    vm.defaultVibrator
                } else {
                    @Suppress("DEPRECATION")
                    context.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
                }
                vibrator.vibrate(VibrationEffect.createOneShot(30L, VibrationEffect.DEFAULT_AMPLITUDE))
            }
        }
        if (!soundOn) return
        // 880Hz at t=0 and 1174.66Hz (D6) at t=120ms, 300ms tails, exponential
        // envelope with the 0.12 peak - the same two-note shape the browser renders.
        Thread {
            runCatching {
                val sampleRate = 44_100
                val total = (0.45 * sampleRate).toInt()
                val pcm = ShortArray(total)
                fun note(startSec: Double, freq: Double) {
                    val start = (startSec * sampleRate).toInt()
                    val len = (0.3 * sampleRate).toInt()
                    for (i in 0 until len) {
                        val idx = start + i
                        if (idx >= total) break
                        val t = i.toDouble() / sampleRate
                        val attack = if (t < 0.02) t / 0.02 else 1.0
                        val decay = Math.exp(-t * 7.5)
                        val envelope = 0.12 * attack * decay
                        val sample = envelope * Math.sin(2.0 * Math.PI * freq * t)
                        pcm[idx] = (pcm[idx] + sample * Short.MAX_VALUE).toInt().toShort()
                    }
                }
                note(0.0, 880.0)
                note(0.12, 1174.66)
                val track = AudioTrack(
                    AudioManager.STREAM_NOTIFICATION,
                    sampleRate,
                    AudioFormat.CHANNEL_OUT_MONO,
                    AudioFormat.ENCODING_PCM_16BIT,
                    pcm.size * 2,
                    AudioTrack.MODE_STATIC,
                )
                track.write(pcm, 0, pcm.size)
                track.play()
                Thread.sleep(520)
                track.release()
            }
        }.start()
    }
}

/** Clipboard helper with an honest toast (web toast.success parity). */
internal fun mirrorCopyText(context: Context, text: String, toast: String) {
    runCatching {
        val cm = context.getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager
        cm.setPrimaryClip(android.content.ClipData.newPlainText("Pulse", text))
        Toast.makeText(context, toast, Toast.LENGTH_SHORT).show()
    }
}

private fun isQuietHoursNow(on: Boolean, start: String, end: String): Boolean =
    app.pulse.protocol.PulseWave8Logic.isQuietHoursNow(on, start, end)

@Composable
internal fun MirrorSettingsScreen(
    openRecovery: Boolean = false,
    repository: PulseRepository,
    session: SessionViewModel,
    viewerId: String,
    onEditProfile: () -> Unit,
    onOpenHub: () -> Unit,
    onClose: () -> Unit,
) {
    val recoveryScope = androidx.compose.runtime.rememberCoroutineScope()
    val recoveryEpoch = repository.attachmentSessionKey()
    val recoveryLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val recoveryRepository = remember(repository, viewerId, recoveryEpoch) { repository.boundToCurrentAccount() }
    fun recoveryCurrent() = recoveryEpoch != null && repository.attachmentSessionKey() == recoveryEpoch &&
        recoveryRepository.viewerId == viewerId &&
        recoveryLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val recoveryBusy = remember(recoveryRepository, viewerId) { androidx.compose.runtime.mutableStateMapOf<String, Boolean>() }
    var recoveryNotice by remember(recoveryRepository, viewerId) { mutableStateOf<String?>(null) }
    fun recover(row: app.pulse.domain.model.OutboxEntry, retry: Boolean) {
        if (recoveryBusy[row.clientId] == true) return
        val target = recoveryRepository
        if (!recoveryCurrent()) return
        recoveryBusy[row.clientId] = true
        recoveryNotice = null
        recoveryScope.launch {
            try {
                if (!recoveryCurrent()) return@launch
                val notice = if (retry) {
                    target.retryOutboxEntryIfUnchanged(row).getOrThrow()
                    "Original message queued for retry."
                } else if (target.discardOutboxEntryIfUnchanged(row)) {
                    "Recovery copy discarded. An in-flight send may still arrive."
                } else "This saved message changed. Review its current state before discarding."
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (recoveryCurrent()) recoveryNotice = notice
            } catch (cancelled: kotlinx.coroutines.CancellationException) {
                throw cancelled
            } catch (error: Exception) {
                if (recoveryCurrent()) recoveryNotice = if (retry) error.message ?: "Couldn't retry this saved message." else "Couldn't discard this saved message. It has not been reported as removed."
            } finally { recoveryBusy.remove(row.clientId) }
        }
    }
    val pendingSettings by repository.observePendingSettings().collectAsState(initial = false)
    val pendingSettingsNotice: @Composable () -> Unit = {
        if (pendingSettings) {
            androidx.compose.material3.TextButton(onClick = {
                val target = repository.boundToCurrentAccount()
                if (target.viewerId == viewerId) session.retryServerPreferences(viewerId, target.attachmentSessionKey())
            }) {
                Text("Settings awaiting server confirmation · Retry", color = SubPageInk.Amber400, fontSize = 12.sp)
            }
        }
    }
    val prefsWire by repository.pulsePrefs.collectAsState(initial = WirePulsePrefs())
    val prefs = prefsWire.resolvedOrDefaults()
    val soundOn by session.soundOn.collectAsState()
    val hapticsOn by session.hapticsOn.collectAsState()
    val quietHoursOn by session.quietHoursOn.collectAsState()
    val quietStart by session.quietStart.collectAsState()
    val quietEnd by session.quietEnd.collectAsState()
    val listFilter by session.chatsListFilter.collectAsState()
    val uiTheme by session.uiTheme.collectAsState()
    val appearanceSaveFailed by session.appearanceSaveFailed.collectAsState()
    val animationIntensity by session.animationIntensity.collectAsState()
    val chatPhotoDownload by session.chatPhotoDownload.collectAsState()
    val messageAlertStyle by session.messageAlertStyle.collectAsState()
    val messageAlertSaveFailed by session.messageAlertSaveFailed.collectAsState()
    val chatPhotoQuality by session.chatPhotoQuality.collectAsState()
    val photoQualityFailed by session.photoQualityFailed.collectAsState()
    val textSizeFloor by session.textSizeFloor.collectAsState()
    val raisedContrast by session.raisedContrast.collectAsState()
    val contrastSaveFailed by session.contrastSaveFailed.collectAsState()
    val textSizeSaveFailed by session.textSizeSaveFailed.collectAsState()
    val photoDownloadSaveFailed by session.photoDownloadSaveFailed.collectAsState()
    val motionSaveFailed by session.motionSaveFailed.collectAsState()
    val darkOverride by session.darkOverride.collectAsState()
    val draftSnapshots by repository.observeDrafts().collectAsState(initial = null)
    val drafts = draftSnapshots?.filterValues { it.isNotBlank() }
    val outbox by repository.observeOutbox().collectAsState(initial = null)
    val localRecovery: @Composable () -> Unit = {
        MirrorComposerRecovery(repository,viewerId)
        MirrorLocalRecovery(repository, viewerId, drafts, outbox,
            onDiscard = { row -> recover(row, retry = false) },
            onRetry = { row -> recover(row, retry = true) },
            busy = recoveryBusy.keys.toSet(), recoveryNotice = recoveryNotice)
    }
    val connected by repository.observeConnected().collectAsState(initial = false)
    val presence by repository.observePresence().collectAsState(initial = emptySet())

    // Retain only the section ID for the same authenticated account, not
    // picker/dialog state, pending writes, drafts, or authenticated data.
    var savedSectionRoute by rememberSaveable(openRecovery) { mutableStateOf(arrayListOf<String>()) }
    val storedSection = reviewedSettingsSectionId(savedSectionRoute, viewerId)
    val section = if (openRecovery) SettingsSection.Recovery
        else SettingsSection.entries.firstOrNull { it != SettingsSection.Recovery && it.name == storedSection }
    fun selectSettingsSection(next: SettingsSection?) {
        savedSectionRoute = if (viewerId.isNotBlank() && next != null && next != SettingsSection.Recovery)
            arrayListOf(viewerId, next.name) else arrayListOf()
    }
    LaunchedEffect(viewerId) {
        if (viewerId.isNotBlank() && savedSectionRoute.firstOrNull()?.let { it != viewerId } == true) {
            savedSectionRoute = arrayListOf()
        }
    }
    val sectionPhase by recoveryLifecycle.currentStateFlow.collectAsState()
    val sectionMotion = sectionPhase == androidx.lifecycle.Lifecycle.State.RESUMED &&
        !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
    val sectionGentle = app.pulse.ui.LocalPulseGentleMotion.current
    val sectionCue = remember(section) { androidx.compose.animation.core.Animatable(1f) }
    var sectionEntered by remember(section) { mutableStateOf(false) }
    LaunchedEffect(section, sectionMotion, sectionGentle) {
        val fresh = section != null && !sectionEntered
        sectionEntered = true
        if (fresh && sectionMotion) {
            sectionCue.snapTo(0f)
            sectionCue.animateTo(1f, androidx.compose.animation.core.tween(if (sectionGentle) 420 else 630,
                easing = androidx.compose.animation.core.LinearEasing))
        } else sectionCue.snapTo(1f)
    }
    var pickerMenu by remember { mutableStateOf<String?>(null) }
    val audienceEpoch = repository.attachmentSessionKey()
    var storyAudienceOpen by remember(repository, viewerId, audienceEpoch, section) { mutableStateOf(false) }
    fun canOpenStoryAudience() = audienceEpoch != null && repository.attachmentSessionKey() == audienceEpoch &&
        repository.viewerId == viewerId && recoveryLifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED
    val openStoryAudience: () -> Unit = {
        if (canOpenStoryAudience()) storyAudienceOpen = true
    }


    fun savePrefs(patch: WirePulsePrefs) {
        val target = repository.boundToCurrentAccount()
        if (target.viewerId != viewerId) return
        session.updateServerPreferences(viewerId, target.attachmentSessionKey(), patch)
    }

    val wallpaperLabel = when (prefs.wallpaper) {
        "aurora" -> "Aurora"
        "dusk" -> "Dusk"
        "forest" -> "Forest"
        "mono" -> "Mono"
        else -> "None"
    }
    val themeLabel = themeDisplayName(PulseUiTheme.fromId(uiTheme))
    var quietNow by remember(quietHoursOn, quietStart, quietEnd) {
        mutableStateOf(isQuietHoursNow(quietHoursOn, quietStart, quietEnd))
    }
    LaunchedEffect(section, quietHoursOn, quietStart, quietEnd) {
        if (section == SettingsSection.Notifications && quietHoursOn) {
            while (true) {
                quietNow = isQuietHoursNow(true, quietStart, quietEnd)
                delay(30_000)
            }
        }
    }

    val hints: Map<SettingsSection, String> = mapOf(
        SettingsSection.Account to (if (viewerId.isBlank()) "Signed out" else "Session"),
        SettingsSection.Appearance to themeLabel,
        SettingsSection.Chat to "${if (prefs.density == "cozy") "Cozy" else "Compact"} · $wallpaperLabel",
        SettingsSection.Notifications to when {
            quietHoursOn -> "Quiet $quietStart - $quietEnd"
            soundOn -> "Alerts on"
            else -> "Alerts off"
        },
        SettingsSection.Privacy to if (prefs.readReceipts) "Read receipts on" else "Read receipts off",
        SettingsSection.Connections to "Spark, Flare, limits, and circles",
        SettingsSection.Realtime to if (connected) "${presence.size} online" else "Offline",
        SettingsSection.Accessibility to if (prefs.reducedMotion) "Reduced motion" else "Full motion",
        SettingsSection.Data to if (drafts == null || outbox == null) "Drafts & outbox"
            else "${drafts?.size} drafts · ${outbox?.size} queued",
        SettingsSection.Support to "Help, requests, and issue reports",
        SettingsSection.About to "v$SETTINGS_VERSION",
    )

    val stageCap = authoredChromeDp(NativePhoneDesign.stageMax.value)
    val pageInset = authoredChromeDp(16f)
    Box(
        Modifier
            .fillMaxSize()
            .then(botanicalSurface(app.pulse.ui.LocalPulseUiTheme.current, Modifier.background(app.pulse.ui.seasonalModalBase(Color(0xFF09090B))))),
    ) {
        if (section == null) {
            SettingsScreenFrame(stageCap, pageInset, root = true, header = {
                SettingsChromeHeader(
                    title = "Settings", font = 28f, line = 34f, stageCap = stageCap, leading = false,
                    actionName = "Close settings", glyph = "LX", onAction = onClose,
                )
            }) {
                pendingSettingsNotice()
                SettingsGroup("Personal") {
                    settingsRootRow(SettingsSection.Account, hints) { selectSettingsSection(SettingsSection.Account) }
                    settingsRootRow(SettingsSection.Appearance, hints) { selectSettingsSection(SettingsSection.Appearance) }
                    settingsRootRow(SettingsSection.Chat, hints) { selectSettingsSection(SettingsSection.Chat) }
                    settingsRootRow(SettingsSection.Connections, hints) { selectSettingsSection(SettingsSection.Connections) }
                    settingsRootRow(SettingsSection.Notifications, hints) { selectSettingsSection(SettingsSection.Notifications) }
                }
                SettingsGroup("System") {
                    settingsRootRow(SettingsSection.Privacy, hints) { selectSettingsSection(SettingsSection.Privacy) }
                    settingsRootRow(SettingsSection.Realtime, hints) { selectSettingsSection(SettingsSection.Realtime) }
                    settingsRootRow(SettingsSection.Accessibility, hints) { selectSettingsSection(SettingsSection.Accessibility) }
                }
                SettingsGroup("Data") {
                    settingsRootRow(SettingsSection.Data, hints) { selectSettingsSection(SettingsSection.Data) }
                }
                SettingsGroup("About") {
                    settingsRootRow(SettingsSection.Support, hints) { selectSettingsSection(SettingsSection.Support) }
                    settingsRootRow(SettingsSection.About, hints) { selectSettingsSection(SettingsSection.About) }
                }
                Text(
                    "Installed version · v$SETTINGS_VERSION",
                    color = settingsSecondaryInk,
                    fontSize = 11.sp,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 6.dp, bottom = 12.dp),
                )
            }
        } else {
            val def = section!!
            SettingsScreenFrame(stageCap, pageInset, root = false, header = {
                SettingsChromeHeader(
                    title = def.label, font = 23f, line = 29f, stageCap = stageCap, leading = true,
                    actionName = if (openRecovery && def == SettingsSection.Recovery) "Back to chat" else "Back to settings",
                    glyph = "LChevronLeft",
                    onAction = { if (openRecovery && def == SettingsSection.Recovery) onClose() else selectSettingsSection(null) },
                )
                Box(Modifier.widthIn(max = stageCap).fillMaxWidth().padding(end = pageInset),
                    contentAlignment = Alignment.CenterEnd) {
                    SettingsSectionTrace(sectionCue, sectionMotion, BotanicalChrome.accent)
                }
            }) {
                pendingSettingsNotice()
                when (def) {
                    SettingsSection.Account -> AccountSection(repository, viewerId, onEditProfile)
                    SettingsSection.Appearance -> AppearanceSection(
                        darkOverride = darkOverride,
                        uiTheme = uiTheme,
                        appearanceSaveFailed = appearanceSaveFailed,
                        animationIntensity=animationIntensity,motionSaveFailed=motionSaveFailed,
                        onIntensity=session::setAnimationIntensity,
                        fxMode = prefs.fxWebglMode,
                        onColorMode = { value -> session.setDarkOverride(value) },
                        onFxMode = { savePrefs(WirePulsePrefs(fxWebglMode = it)) },
                        onMenu = { pickerMenu = it },
                        onRestoreAppearance = { session.setUiTheme(PulseUiTheme.GLASS.id) },
                    )
                    SettingsSection.Chat -> ChatSection(
                        repository = repository,
                        owner = viewerId,
                        prefs = prefs,
                        listFilter = listFilter,
                        localRecovery = localRecovery,
                        onPrefs = { savePrefs(it) },
                        onListFilter = { value -> session.setChatsListFilter(value) },
                    )
                    SettingsSection.Notifications -> NotificationsSection(
                        repository = repository,
                        owner = viewerId,
                        prefs = prefs,
                        soundOn = soundOn,
                        hapticsOn = hapticsOn,
                        style = messageAlertStyle,
                        saveFailed = messageAlertSaveFailed,
                        onPack = session::setMessageSoundPack,
                        onVibration = session::setMessageVibration,
                        quietHoursOn = quietHoursOn,
                        quietStart = quietStart,
                        quietEnd = quietEnd,
                        quietNow = quietNow,
                        onSoundOn = { value -> session.setSoundOn(value) },
                        onPrefs = { savePrefs(it) },
                        onQuietOn = { value -> session.setQuietHoursOn(value) },
                        onQuietStart = { value -> session.setQuietStart(value) },
                        onQuietEnd = { value -> session.setQuietEnd(value) },
                    )
                    SettingsSection.Privacy -> PrivacySection(repository, prefs, viewerId, connected, openStoryAudience) { savePrefs(it) }
                    SettingsSection.Connections -> ConnectionsSection(repository, openStoryAudience)
                    SettingsSection.Realtime -> RealtimeSection(repository, connected, presence.size)
                    SettingsSection.Accessibility -> AccessibilitySection(
                        textSizeFloor=textSizeFloor,textSizeSaveFailed=textSizeSaveFailed,onTextSize=session::setTextSizeFloor,
                        raisedContrast=raisedContrast,contrastSaveFailed=contrastSaveFailed,onContrast=session::setRaisedContrast,
                        prefs = prefs,
                        hapticsOn = hapticsOn,
                        onPrefs = { savePrefs(it) },
                        onHaptics = { value -> session.setHapticsOn(value) },
                    )
                    SettingsSection.Recovery -> localRecovery()
                    SettingsSection.Data -> DataSection(
                        photoDownload=chatPhotoDownload,photoDownloadSaveFailed=photoDownloadSaveFailed,
                        onPhotoDownload=session::setChatPhotoDownload,
                        photoQuality=chatPhotoQuality,photoQualityFailed=photoQualityFailed,onPhotoQuality=session::setChatPhotoQuality,
                        readBackup = session::readDevicePreferenceBackup,
                        restoreBackup = session::restoreDevicePreferenceBackup,
                        repository = repository,
                        viewerId = viewerId,
                        localRecovery = localRecovery,
                        onOpenHub = {
                            selectSettingsSection(null)
                            onOpenHub()
                        },
                    )
                    SettingsSection.Support -> AnuxeveSupportPanel(repository, viewerId, Modifier.padding(horizontal = 12.dp))
                    SettingsSection.About -> AboutSection()
                }
            }
        }
        if (storyAudienceOpen && audienceEpoch != null &&
            repository.viewerId == viewerId && repository.attachmentSessionKey() == audienceEpoch) {
            StoryAudienceSettingsDialog(repository, viewerId) { storyAudienceOpen = false }
        }
        when (pickerMenu) {
            "ui-theme" -> MirrorSettingsMenu(
                title = "App theme",
                width = 272.dp,
                rows = UI_THEMES.map { (id, label, glyph) ->
                    MirrorSettingsMenuRow(
                        glyph, label, if (uiTheme == id) "check" else "", id, PulseUiTheme.fromId(id),
                    )
                },
                footnote = THEME_DETAIL[uiTheme],
                onPick = {
                    session.setUiTheme(it)
                    pickerMenu = null
                },
                onDismiss = { pickerMenu = null },
            )

        }
    }
}

/**
 * Headings are authored navigation ink. Let a genuinely narrow lane pan the
 * full heading instead of squeezing it, ellipsizing it, or wrapping chrome.
 * Native accessible body controls and explanatory copy keep their own scale.
 */
@Composable
private fun SettingsChromeHeading(title: String, font: Float, line: Float, modifier: Modifier = Modifier) {
    val scroll = rememberScrollState()
    Text(title, color = settingsTitleInk, fontSize = authoredChromeSp(font),
        lineHeight = authoredChromeSp(line), fontWeight = FontWeight.SemiBold,
        maxLines = 1, softWrap = false, modifier = modifier.semantics { heading() }.horizontalScroll(scroll))
}

internal fun settingsHeaderNeedsWholeScroll(available: Dp, header: Dp, nextTarget: Dp): Boolean =
    available < header + nextTarget

@Composable
private fun SettingsScreenFrame(
    stageCap: Dp,
    pageInset: Dp,
    root: Boolean,
    header: @Composable () -> Unit,
    content: @Composable () -> Unit,
) {
    val headerHeight = maxOf(48.dp, authoredChromeDp(48f)) + authoredChromeDp(if (root) 24f else 20f)
    val scroll = rememberScrollState()
    val nextTarget = maxOf(48.dp, authoredChromeDp(56f))
    BoxWithConstraints(Modifier.fillMaxSize().shellDestinationViewport(dockFootprint = null),
        contentAlignment = Alignment.TopCenter) {
        val scrollWhole = settingsHeaderNeedsWholeScroll(maxHeight, headerHeight, nextTarget)
        Column(Modifier.fillMaxSize().then(if (scrollWhole) Modifier.verticalScroll(scroll) else Modifier),
            horizontalAlignment = Alignment.CenterHorizontally) {
            header()
            Column(
                Modifier.widthIn(max = stageCap).fillMaxWidth()
                    .then(if (scrollWhole) Modifier else Modifier.weight(1f).verticalScroll(scroll))
                    .padding(horizontal = pageInset)
                    .padding(bottom = 48.dp),
            ) { content() }
        }
    }
}

@Composable
private fun SettingsChromeHeader(
    title: String, font: Float, line: Float, stageCap: Dp, leading: Boolean,
    actionName: String, glyph: String, onAction: () -> Unit,
) {
    val optical = authoredChromeDp(48f)
    val actionSize = maxOf(48.dp, optical)
    val action: @Composable () -> Unit = {
        Box(
            Modifier.size(actionSize).clip(CircleShape)
                .clickable(role = Role.Button, onClick = onAction)
                .semantics { contentDescription = actionName },
            contentAlignment = Alignment.Center,
        ) {
            Box(
                Modifier.size(optical).clip(CircleShape).background(BotanicalChrome.field)
                    .then(if (leading && app.pulse.ui.LocalPulseHighContrast.current)
                        Modifier.border(authoredChromeDp(1f), settingsOutline, CircleShape) else Modifier),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon(glyph, tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(20f)))
            }
        }
    }
    Row(
        Modifier.widthIn(max = stageCap).fillMaxWidth()
            .padding(horizontal = authoredChromeDp(if (leading) 16f else 18f),
                vertical = authoredChromeDp(if (leading) 0f else 12f))
            .padding(top = authoredChromeDp(if (leading) 8f else 0f)),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(if (leading) 8f else 0f)),
    ) {
        if (leading) action()
        SettingsChromeHeading(title, font, line, Modifier.weight(1f))
        if (!leading) action()
    }
}

@Composable
private fun SettingsSectionTrace(cue: androidx.compose.animation.core.Animatable<Float, *>, enabled: Boolean, ink: Color) {
    val unit = authoredChromeDp(1f)
    androidx.compose.foundation.Canvas(Modifier.size(authoredChromeDp(33f), authoredChromeDp(12f))) {
        val y = size.height * .5f
        val x = size.width * .67f
        val points = listOf(
            androidx.compose.ui.geometry.Offset(0f, y), androidx.compose.ui.geometry.Offset(x - (unit * 5f).toPx(), y),
            androidx.compose.ui.geometry.Offset(x - (unit * 1f).toPx(), y - (unit * 4f).toPx()),
            androidx.compose.ui.geometry.Offset(x + (unit * 3f).toPx(), y),
            androidx.compose.ui.geometry.Offset(x - (unit * 1f).toPx(), y + (unit * 4f).toPx()),
            androidx.compose.ui.geometry.Offset(x - (unit * 5f).toPx(), y), androidx.compose.ui.geometry.Offset(size.width, y),
        )
        val trace = androidx.compose.ui.graphics.Path().apply {
            moveTo(points.first().x, points.first().y)
            points.drop(1).forEach { lineTo(it.x, it.y) }
        }
        drawPath(trace, ink.copy(alpha = .30f), style = androidx.compose.ui.graphics.drawscope.Stroke((unit * .8f).toPx()))
        val t = if (enabled) cue.value else 1f
        if (t > 0f && t < 1f) {
            val length = androidx.compose.ui.graphics.PathMeasure().apply { setPath(trace, false) }
            val streak = androidx.compose.ui.graphics.Path()
            length.getSegment(length.length * (t - .40f).coerceAtLeast(0f), length.length * t, streak, true)
            drawPath(streak, ink.copy(alpha = (1f - kotlin.math.abs(t * 2f - 1f)) * .85f),
                style = androidx.compose.ui.graphics.drawscope.Stroke((unit * 1.3f).toPx(), cap = androidx.compose.ui.graphics.StrokeCap.Round))
        }
    }
}

// root + shared building blocks

private val settingsSecondaryInk: Color
    @Composable get() = BotanicalChrome.muted

private val settingsTitleInk: Color
    @Composable get() = BotanicalChrome.text

private val settingsOutline: Color
    @Composable get() = BotanicalChrome.border

@Composable
private fun SettingsGroup(label: String, content: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth().padding(bottom = authoredChromeDp(18f))) {
        SettingsChromeHeading(label, 16f, 20f,
            Modifier.fillMaxWidth().padding(start = authoredChromeDp(6f), bottom = authoredChromeDp(7f)))
        Column(Modifier.fillMaxWidth().profileSeasonalPanel().padding(authoredChromeDp(4f))) { content() }
    }
}

@Composable
private fun settingsRootRow(def: SettingsSection, hints: Map<SettingsSection, String>, onOpen: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    Row(
        Modifier
            .fillMaxWidth()
            .heightIn(min = maxOf(48.dp, authoredChromeDp(56f)))
            .clip(RoundedCornerShape(authoredChromeDp(14f)))
            .background(if (pressed) BotanicalChrome.pressedSurface else Color.Transparent)
            .clickable(interactionSource = interaction, indication = null, role = Role.Button, onClick = onOpen)
            .padding(horizontal = authoredChromeDp(10f), vertical = authoredChromeDp(9f)),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(11f)),
    ) {
        SettingsIconTile(def.glyph, phosphor = true)
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(authoredChromeDp(2f))) {
            Text(def.label, color = settingsTitleInk, fontSize = 16.sp, fontWeight = FontWeight.Medium)
            hints[def]?.takeIf(String::isNotBlank)?.let {
                Text(it, color = settingsSecondaryInk, fontSize = 13.sp, lineHeight = 18.sp)
            }
        }
        MirrorLucideIcon("LChevronRight", tint = settingsSecondaryInk, modifier = Modifier.size(authoredChromeDp(16f)))
    }
}

@Composable
private fun SettingsIconTile(glyph: String, phosphor: Boolean = false, connectionSignal: String? = null) {
    val facet = BotanicalChrome.accent
    val shell = RoundedCornerShape(authoredChromeDp(12f))
    Box(
        Modifier
            .size(authoredChromeDp(36f))
            .clip(shell)
            .background(BotanicalChrome.field)
            .then(if (app.pulse.ui.LocalPulseHighContrast.current) Modifier.border(authoredChromeDp(1f), settingsOutline, shell) else Modifier),
        contentAlignment = Alignment.Center,
    ) {
        if (connectionSignal != null) {
            ConnectionSignalMark(connectionSignal, null, facet, Modifier.size(authoredChromeDp(19f)))
        } else if (phosphor) {
            MirrorPhosphorIcon(glyph, tint = facet, modifier = Modifier.size(authoredChromeDp(19f)))
        } else {
            MirrorLucideIcon(glyph, tint = facet, modifier = Modifier.size(authoredChromeDp(19f)))
        }
    }
}

@Composable
private fun SettingsStatusBadge(tone: String, text: String) {
    val (bg, fg) = when (tone) {
        "ok" -> BotanicalChrome.accent.copy(alpha = 0.14f) to BotanicalChrome.accent
        "warn" -> Color(0x1AF59E0B) to SubPageInk.Amber400
        "off" -> Color(0x1AF43F5E) to SubPageInk.Rose400
        else -> BotanicalChrome.field to settingsSecondaryInk
    }
    Box(
        Modifier
            .clip(CircleShape)
            .background(bg)
            .padding(horizontal = authoredChromeDp(10f), vertical = authoredChromeDp(5f)),
    ) {
        Text(text, color = fg, fontSize = 11.sp, fontWeight = FontWeight.Bold)
    }
}

/**
 * One stable text lane for label and explanatory copy. A competing value,
 * switch or action moves below the text only if the actual rendered title
 * and rail cannot both fit; the OS still owns font scaling and line breaks.
 */
internal data class SettingsLaneChrome(val gap: Dp, val below: Dp, val band: Dp, val fallback: Dp)

internal fun settingsControlMeasure(
    titleWidthPx: Int,
    hasRail: Boolean,
    hasMarker: Boolean,
    chrome: SettingsLaneChrome = SettingsLaneChrome(11.dp, 6.dp, 48.dp, 560.dp),
) = MeasurePolicy { children, bounds ->
    val width = if (bounds.hasBoundedWidth) bounds.maxWidth else bounds.constrainWidth(chrome.fallback.roundToPx())
    val gap = chrome.gap.roundToPx()
    val below = chrome.below.roundToPx()
    val leading = children[0].measure(Constraints(maxWidth = width, maxHeight = bounds.maxHeight))
    val trailing = if (hasMarker) children.last().measure(
        Constraints(maxWidth = (width - leading.width).coerceAtLeast(0), maxHeight = bounds.maxHeight)
    ) else null
    val start = (leading.width + gap).coerceAtMost(width)
    val end = ((trailing?.width ?: 0) + if (trailing != null) gap else 0).coerceAtMost(width - start)
    val fullText = width - start - end
    val rail = if (hasRail) children[2].measure(
        Constraints(maxWidth = fullText, maxHeight = bounds.maxHeight)
    ).takeIf { it.width > 0 && it.height > 0 } else null
    val inlineSpace = (fullText - if (rail != null) rail.width + gap else 0).coerceAtLeast(0)
    val stack = rail != null && inlineSpace < titleWidthPx
    val contentWidth = if (stack) fullText else inlineSpace
    val railReserve = if (stack) checkNotNull(rail).height + below else 0
    val body = children[1].measure(Constraints(
        minWidth = contentWidth,
        maxWidth = contentWidth,
        maxHeight = if (bounds.hasBoundedHeight) (bounds.maxHeight - railReserve).coerceAtLeast(0) else Constraints.Infinity,
    ))
    val top = maxOf(leading.height, body.height, trailing?.height ?: 0, if (stack) 0 else rail?.height ?: 0)
    val firstBand = minOf(top, chrome.band.roundToPx())
    val h = bounds.constrainHeight(if (stack) maxOf(top, body.height + railReserve) else top)
    fun y(childHeight: Int) = ((firstBand - childHeight) / 2).coerceAtLeast(0)
    layout(width, h) {
        leading.placeRelative(0, y(leading.height))
        val textY = if (stack) 0 else y(body.height)
        body.placeRelative(start, textY)
        trailing?.placeRelative(width - trailing.width, y(trailing.height))
        rail?.placeRelative(if (stack) start else width - end - rail.width,
            if (stack) textY + body.height + below else y(rail.height))
    }
}

@Composable
private fun settingsIntrinsicLine(label: String, size: androidx.compose.ui.unit.TextUnit, weight: FontWeight? = null): Int {
    val style = LocalTextStyle.current.merge(TextStyle(fontSize = size, fontWeight = weight))
    return rememberTextMeasurer().measure(AnnotatedString(label), style, softWrap = false, maxLines = 1).size.width
}

@Composable
private fun SettingsControlLanes(
    title: String,
    caption: String,
    modifier: Modifier,
    titleSize: androidx.compose.ui.unit.TextUnit = 15.sp,
    captionSize: androidx.compose.ui.unit.TextUnit = 13.sp,
    captionLine: androidx.compose.ui.unit.TextUnit = 18.sp,
    titleWeight: FontWeight = FontWeight.Medium,
    icon: @Composable () -> Unit,
    rail: @Composable (() -> Unit)? = null,
    marker: @Composable (() -> Unit)? = null,
) {
    val titleStyle = LocalTextStyle.current.merge(TextStyle(fontSize = titleSize, fontWeight = titleWeight))
    val text = rememberTextMeasurer()
    val titleWidth = text.measure(AnnotatedString(title), titleStyle, softWrap = false, maxLines = 1).size.width
    val chrome = SettingsLaneChrome(authoredChromeDp(11f), authoredChromeDp(6f),
        authoredChromeDp(48f), authoredChromeDp(560f))
    val policy = remember(titleWidth, rail != null, marker != null, chrome) {
        settingsControlMeasure(titleWidth, rail != null, marker != null, chrome)
    }
    Layout(modifier = modifier, measurePolicy = policy, content = {
        Box { icon() }
        Column(verticalArrangement = Arrangement.spacedBy(authoredChromeDp(3f))) {
            Text(title, color = settingsTitleInk, style = titleStyle)
            if (caption.isNotBlank()) Text(caption, color = settingsSecondaryInk, fontSize = captionSize, lineHeight = captionLine)
        }
        if (rail != null) Box { rail() }
        if (marker != null) Box { marker() }
    })
}

@Composable
private fun SettingsStaticRow(
    glyph: String,
    title: String,
    caption: String,
    trailing: @Composable (() -> Unit)? = null,
) {
    SettingsControlLanes(title, caption,
        modifier = Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
        icon = { SettingsIconTile(glyph) },
        rail = trailing,
    )
}

@Composable
private fun SettingsToggleRow(
    glyph: String,
    title: String,
    description: String,
    checked: Boolean,
    enabled: Boolean = true,
    connectionSignal: String? = null,
    onCheckedChange: (Boolean) -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    SettingsControlLanes(title, description, modifier = Modifier
        .fillMaxWidth()
        .heightIn(min = 48.dp)
        .clip(RoundedCornerShape(authoredChromeDp(16f)))
        .background(if (pressed) BotanicalChrome.pressedSurface else Color.Transparent)
        .toggleable(
            value = checked,
            interactionSource = interaction,
            indication = null,
            enabled = enabled,
            role = Role.Switch,
            onValueChange = onCheckedChange,
        )
        .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
        icon = { SettingsIconTile(glyph, connectionSignal = connectionSignal) },
        rail = { SettingsSwitch(checked = checked, enabled = enabled) },
    )
}

/** Decorative jewel surface; the row retains the native switch semantics. */
@Composable
private fun SettingsSwitch(checked: Boolean, enabled: Boolean) {
    val live = LocalDensity.current
    val optical = authoredChromeDp(1f)
    val chromeDensity = Density(with(live) { optical.toPx() }, live.fontScale)
    // This subtree is a Canvas only, not the parent native Switch target/semantics.
    CompositionLocalProvider(LocalDensity provides chromeDensity) {
        app.pulse.ui.SettingsJewelSwitch(checked, enabled, BotanicalChrome.accent, BotanicalChrome.field,
            BotanicalChrome.text, BotanicalChrome.border)
    }
}

@Composable
private fun SettingsPickerRow(
    glyph: String,
    title: String,
    caption: String,
    value: String,
    onClick: () -> Unit,
) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    SettingsControlLanes(title, caption, modifier = Modifier
        .fillMaxWidth()
        .heightIn(min = 48.dp)
        .clip(RoundedCornerShape(authoredChromeDp(16f)))
        .background(if (pressed) BotanicalChrome.pressedSurface else Color.Transparent)
        .clickable(interactionSource = interaction, indication = null, role = Role.Button, onClick = onClick)
        .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
        captionSize = 12.sp,
        captionLine = 16.sp,
        icon = { SettingsIconTile(glyph) },
        rail = { Text(value, color = BotanicalChrome.accent, fontSize = 12.sp, fontWeight = FontWeight.SemiBold) },
        marker = { MirrorLucideIcon("LChevronRight", tint = BotanicalChrome.control(SubPageInk.Zinc600, 0xFFAA96A6, 0xFF8DA8A1), modifier = Modifier.size(authoredChromeDp(16f))) },
    )
}

@Composable
private fun SettingsPickerBlock(
    glyph: String,
    title: String,
    caption: String,
    content: @Composable () -> Unit,
) {
    Column(Modifier.padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(12f))) {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(bottom = authoredChromeDp(10f)),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(12f)),
        ) {
            SettingsIconTile(glyph)
            Column(Modifier.weight(1f)) {
                Text(title, color = settingsTitleInk, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                if (caption.isNotBlank()) {
                    Text(caption, color = settingsSecondaryInk, fontSize = 12.sp, lineHeight = 16.sp)
                }
            }
        }
        content()
    }
}

@Composable
private fun SettingsDockIconSwatches(
    selected: app.pulse.ui.DockIconStyle,
    capsule: Boolean,
    onSelect: (app.pulse.ui.DockIconStyle) -> Unit,
) {
    val sampleTabs = remember { listOf(MirrorTab.Chats, MirrorTab.Contacts, MirrorTab.Hub, MirrorTab.Profile) }
    val shape = RoundedCornerShape(authoredChromeDp(14f))
    Column(Modifier.selectableGroup(), verticalArrangement = Arrangement.spacedBy(authoredChromeDp(6f))) {
        app.pulse.ui.DockIconStyle.entries.forEach { style ->
            val active = style == selected
            Row(
                Modifier.fillMaxWidth().clip(shape)
                    .background(if (active) BotanicalChrome.selectionLow else Color.Transparent)
                    .border(authoredChromeDp(1f), if (active) BotanicalChrome.accent else BotanicalChrome.border, shape)
                    .selectable(selected = active, role = Role.RadioButton, onClick = { if (!active) onSelect(style) })
                    .heightIn(min = maxOf(48.dp, authoredChromeDp(52f)))
                    .padding(horizontal = authoredChromeDp(10f), vertical = authoredChromeDp(8f)),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
            ) {
                Text(style.label, modifier = Modifier.weight(1f), color = BotanicalChrome.text, fontSize = 13.sp,
                    fontWeight = if (active) FontWeight.Bold else FontWeight.Medium)
                Row(horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
                    sampleTabs.forEachIndexed { index, tab ->
                        val ink = if (index == 0) BotanicalChrome.text else BotanicalChrome.muted
                        val glyphSize = Modifier.size(authoredChromeDp(16f))
                        if (capsule) MirrorCapsuleNavigationGlyph(tab, style, ink, glyphSize)
                        else MirrorNavigationGlyph(tab, style, ink, glyphSize)
                    }
                }
            }
        }
    }
    if (!capsule) {
        Text("Classic and Outline share symbols in this layout.", color = settingsSecondaryInk,
            fontSize = 12.sp, modifier = Modifier.padding(top = authoredChromeDp(6f)))
    }
}

/** The glass-pill segmented picker with the filled active segment. */
@Composable
private fun SettingsPillPicker(
    value: String,
    options: List<Pair<String, String>>,
    glyphFor: (String) -> String? = { null },
    alwaysStack: Boolean = false,
    onChange: (String) -> Unit,
) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val measurer = rememberTextMeasurer()
        val density = androidx.compose.ui.platform.LocalDensity.current
        val groupInset = authoredChromeDp(4f)
        val optionGap = authoredChromeDp(4f)
        val optionInset = authoredChromeDp(8f)
        val glyphInk = authoredChromeDp(14f)
        val glyphGap = authoredChromeDp(5f)
        val boldLabel = LocalTextStyle.current.merge(TextStyle(fontSize = 12.5.sp, fontWeight = FontWeight.Bold))
        val minCellPx = options.maxOfOrNull { (id, label) ->
            val line = measurer.measure(AnnotatedString(label), boldLabel, softWrap = false, maxLines = 1).size.width
            with(density) { maxOf(48.dp.roundToPx(), line + (optionInset * 2 + if (glyphFor(id) != null) glyphInk + glyphGap else 0.dp).roundToPx()) }
        } ?: 0
        // Equal cells: compare the actual widest label and its glyph with the available width.
        val stacked = alwaysStack || options.size > 4 || with(density) {
            val required = options.size * minCellPx + (groupInset * 2 + optionGap * (options.size - 1).coerceAtLeast(0)).roundToPx()
            maxWidth.roundToPx() < required
        }
        val stronger = app.pulse.ui.LocalPulseHighContrast.current
        val shape = RoundedCornerShape(authoredChromeDp(18f))
        val group = Modifier.fillMaxWidth()
            .clip(shape)
            .background(if (stronger) BotanicalChrome.field else BotanicalChrome.composerField)
            .border(authoredChromeDp(if (stronger) 1.5f else 1f), settingsOutline, shape)
            .padding(groupInset)
            .selectableGroup()

        val option: @Composable (String, String, Modifier) -> Unit = { id, label, modifier ->
            val active = value == id
            val fg = if (active) BotanicalChrome.text else BotanicalChrome.muted
            val optionShape = RoundedCornerShape(authoredChromeDp(14f))
            Row(
                modifier
                    .sizeIn(minWidth = 48.dp, minHeight = 48.dp)
                    .clip(optionShape)
                    .background(if (active) BotanicalChrome.selectionLow else Color.Transparent)
                    .then(if (active && stronger) Modifier.border(authoredChromeDp(1.5f), BotanicalChrome.text, optionShape) else Modifier)
                    .selectable(selected = active, role = Role.RadioButton) { if (!active) onChange(id) }
                    .padding(horizontal = optionInset, vertical = optionInset),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = if (stacked) Arrangement.Start else Arrangement.Center,
            ) {
                glyphFor(id)?.let { glyph ->
                    MirrorLucideIcon(glyph, tint = if (active) BotanicalChrome.accent else fg, modifier = Modifier.size(glyphInk))
                    Spacer(Modifier.width(glyphGap))
                }
                Text(label, color = fg, fontSize = 12.5.sp, fontWeight = if (active) FontWeight.Bold else FontWeight.Medium,
                    modifier = if (stacked) Modifier.weight(1f) else Modifier)
                if (stacked && active) {
                    Spacer(Modifier.width(authoredChromeDp(6f)))
                    MirrorLucideIcon("LCheck", tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(16f)))
                }
            }
        }

        if (stacked) {
            Column(group, verticalArrangement = Arrangement.spacedBy(optionGap)) {
                options.forEach { (id, label) -> option(id, label, Modifier.fillMaxWidth()) }
            }
        } else {
            Row(group, horizontalArrangement = Arrangement.spacedBy(optionGap)) {
                options.forEach { (id, label) -> option(id, label, Modifier.weight(1f)) }
            }
        }
    }
}

@Composable
private fun SettingsActionRow(
    glyph: String,
    title: String,
    caption: String,
    actionLabel: String,
    enabled: Boolean = true,
    onAction: () -> Unit,
) {
    val stronger = app.pulse.ui.LocalPulseHighContrast.current
    SettingsControlLanes(title, caption,
        modifier = Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
        titleSize = 14.sp, titleWeight = FontWeight.SemiBold, captionSize = 12.sp, captionLine = 16.sp,
        icon = { SettingsIconTile(glyph) },
        rail = {
            val shape = RoundedCornerShape(authoredChromeDp(18f))
            Box(
                Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp).clip(shape)
                    .border(authoredChromeDp(1f), if (enabled && !stronger) Color(0x4DF43F5E) else settingsOutline, shape)
                    .clickable(enabled = enabled, role = Role.Button, onClick = onAction)
                    .padding(horizontal = authoredChromeDp(14f), vertical = authoredChromeDp(6f)),
                contentAlignment = Alignment.Center,
            ) {
                Text(actionLabel,
                    color = if (stronger) settingsTitleInk else if (enabled) SubPageInk.Rose400 else settingsSecondaryInk,
                    fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
            }
        },
    )
}

@Composable
private fun SettingsFooterNote(text: String) {
    Text(
        text,
        color = settingsSecondaryInk,
        fontSize = 11.5.sp,
        lineHeight = 17.sp,
        modifier = Modifier
            .fillMaxWidth()
            .padding(start = authoredChromeDp(8f), end = authoredChromeDp(8f), bottom = authoredChromeDp(16f)),
    )
}

// Centered glass menu popups (web GlassMenu language)

private data class MirrorSettingsMenuRow(
    val glyph: String, val label: String, val trailing: String, val id: String,
    val appearance: PulseUiTheme? = null,
)

@Composable
private fun ThemeMaterialPreview(theme: PulseUiTheme) {
    val shape = RoundedCornerShape(authoredChromeDp(8f))
    val base = Modifier.background(Brush.verticalGradient(listOf(theme.pageBaseDarkTop ?: theme.surface(true), theme.pageBaseDark)))
    Box(
        Modifier.size(width = authoredChromeDp(46f), height = authoredChromeDp(34f))
            .clip(shape)
            .then(botanicalSurface(theme, base, dark = true, preview = true))
            .border(authoredChromeDp(1f), theme.accentDark.copy(alpha = 0.45f), shape),
    ) {
        if (theme.isSeasonal) {
            app.pulse.ui.PulseSeasonImprint(theme,
                Modifier.align(Alignment.CenterEnd).padding(end = authoredChromeDp(3f)).size(authoredChromeDp(25f)))
        } else Box(
            Modifier.align(Alignment.BottomStart).padding(authoredChromeDp(5f)).size(width = authoredChromeDp(14f), height = authoredChromeDp(4f))
                .clip(CircleShape)
                .background(Brush.horizontalGradient(listOf(theme.accentDark, theme.accent2Dark))),
        )
    }
}


@Composable
private fun MirrorSettingsMenu(
    title: String,
    width: Dp,
    rows: List<MirrorSettingsMenuRow>,
    footnote: String?,
    onPick: (String) -> Unit,
    onDismiss: () -> Unit,
) {
    val authoredWidth = authoredChromeDp(width.value)
    val maxMenu = authoredChromeDp(480f)
    Dialog(onDismissRequest = onDismiss) {
        BoxWithConstraints(Modifier.width(authoredWidth)) {
            Column(
                Modifier.fillMaxWidth()
                    .heightIn(max = minOf(maxHeight, maxMenu, maxOf(maxHeight * .70f, minOf(maxHeight, 96.dp))))
                    .clip(RoundedCornerShape(authoredChromeDp(16f)))
                    .background(BotanicalChrome.sheet)
                    .border(authoredChromeDp(1f), BotanicalChrome.border, RoundedCornerShape(authoredChromeDp(16f)))
                    .verticalScroll(rememberScrollState())
                    .padding(authoredChromeDp(6f))
                    .selectableGroup(),
            ) {
                Text(
                    title,
                    color = BotanicalChrome.muted,
                    fontSize = authoredChromeSp(12f),
                    lineHeight = authoredChromeSp(17f),
                    fontWeight = FontWeight.Bold,
                    letterSpacing = authoredChromeSp(1.4f),
                    maxLines = 1,
                    softWrap = false,
                    modifier = Modifier.padding(start = authoredChromeDp(12f), end = authoredChromeDp(12f),
                        top = authoredChromeDp(10f), bottom = authoredChromeDp(4f))
                        .semantics { heading() }.horizontalScroll(rememberScrollState()),
                )
                for (row in rows) {
                    val interaction = remember { MutableInteractionSource() }
                    val pressed by interaction.collectIsPressedAsState()
                    val active = row.trailing == "check"
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(authoredChromeDp(12f)))
                            .heightIn(min = 48.dp)
                            .background(when {
                                active -> BotanicalChrome.selectionLow
                                pressed -> BotanicalChrome.accent.copy(alpha = 0.09f)
                                else -> Color.Transparent
                            })
                            .selectable(
                                selected = active,
                                interactionSource = interaction,
                                indication = null,
                                role = Role.RadioButton,
                                onClick = { onPick(row.id) },
                            )
                            .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(10f)),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(12f)),
                    ) {
                        if (row.appearance != null) {
                            ThemeMaterialPreview(row.appearance)
                        } else {
                            MirrorLucideIcon(
                                row.glyph,
                                tint = if (active) BotanicalChrome.accent else BotanicalChrome.muted,
                                modifier = Modifier.size(authoredChromeDp(18f)),
                            )
                        }
                        Text(
                            row.label,
                            color = BotanicalChrome.text,
                            fontSize = 13.5.sp,
                            fontWeight = if (active) FontWeight.SemiBold else FontWeight.Medium,
                            modifier = Modifier.weight(1f),
                        )
                        if (active) {
                            MirrorLucideIcon("LCheck", tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(16f)))
                        } else if (row.trailing.isNotEmpty()) {
                            Text(
                                row.trailing.uppercase(),
                                color = BotanicalChrome.faint,
                                fontSize = 10.sp,
                                fontWeight = FontWeight.SemiBold,
                                letterSpacing = 1.sp,
                            )
                        }
                    }
                }
                if (footnote != null) {
                    Spacer(
                        Modifier
                            .height(1.dp)
                            .fillMaxWidth()
                            .background(BotanicalChrome.border)
                            .padding(top = 4.dp),
                    )
                    Text(
                        footnote,
                        color = BotanicalChrome.faint,
                        fontSize = 11.sp,
                        lineHeight = 15.sp,
                        modifier = Modifier.padding(start = 12.dp, end = 12.dp, top = 8.dp, bottom = 6.dp),
                    )
                }
            }
        }
    }
}

// ACCOUNT

@Composable
private fun AccountSection(repository: PulseRepository, viewerId: String, onEditProfile: () -> Unit) {
    val context = LocalContext.current
    var profile by remember { mutableStateOf<app.pulse.domain.model.UserProfile?>(null) }
    LaunchedEffect(viewerId) {
        if (viewerId.isNotBlank()) {
            profile = runCatching { repository.userProfile(viewerId) }.getOrNull()?.getOrNull()
        }
    }
    val user = profile
    val statusLine = (user?.statusText ?: "").ifBlank { user?.about ?: "" }

    AnuxeveMembershipPanel(repository,viewerId,viewerId,Modifier.padding(horizontal=12.dp))
    NativePlayMembershipPanel(repository, viewerId, Modifier.padding(horizontal = 12.dp))
    NativePaidChatAppearancePanel(repository, viewerId, Modifier.padding(horizontal = 12.dp))
    NativeCommunityPreviewPanel(repository, viewerId, Modifier.padding(horizontal = 12.dp))
    NativeLegacyInvitationPanel(repository, viewerId, Modifier.padding(horizontal = 12.dp))
    NativeCommunitiesEntry(repository, viewerId, Modifier.padding(horizontal = 12.dp))
    AnuxeveSecurityPanel(repository,viewerId,Modifier.padding(horizontal=12.dp))
    SettingsGroup("Profile") {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(14.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            MirrorAvatar(
                name = user?.name ?: viewerId,
                color = user?.color,
                isGroup = false,
                groupId = "",
                online = false,
                showPresence = false,
                sizeDp = 52,
                cornerDp = 26,
            )
            Column(Modifier.weight(1f)) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Text(
                        user?.name ?: "Signed out",
                        color = BotanicalChrome.control(SubPageInk.Zinc50, 0xFFF8EFF6, 0xFFECF5F1),
                        fontSize = 15.5.sp,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    Box(
                        Modifier
                            .clip(RoundedCornerShape(6.dp))
                            .background(Color(0x1AF59E0B))
                            .padding(horizontal = 6.dp, vertical = 2.dp),
                    ) {
                        Text(
                            "YOU",
                            color = SubPageInk.Amber400,
                            fontSize = 9.5.sp,
                            fontWeight = FontWeight.Bold,
                            letterSpacing = 0.8.sp,
                        )
                    }
                }
                Text(
                    if (!user?.handle.isNullOrBlank()) "@${user?.handle}" else "No handle yet",
                    color = settingsSecondaryInk,
                    fontSize = 12.5.sp,
                )
                if (statusLine.isNotBlank()) {
                    Text(
                        statusLine,
                        color = settingsSecondaryInk,
                        fontSize = 12.sp,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                user?.createdAtIso?.let { iso ->
                    val parsed = runCatching { java.time.Instant.parse(iso) }.getOrNull()
                    if (parsed != null) {
                        val stamp = java.time.format.DateTimeFormatter.ofPattern("MMM yyyy")
                            .withZone(java.time.ZoneId.systemDefault()).format(parsed)
                        Text(
                            "Member since $stamp",
                            color = settingsSecondaryInk,
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Medium,
                            modifier = Modifier.padding(top = 2.dp),
                        )
                    }
                }
            }
        }
        SettingsPickerRow(
            glyph = "LUserRound",
            title = "Edit profile",
            caption = "Name, handle, status and avatar - in the Profile tab",
            value = "Open",
            onClick = onEditProfile,
        )
    }

    SettingsGroup("Session") {
        Row(
            Modifier
                .fillMaxWidth()
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            SettingsIconTile("LCopy")
            Column(Modifier.weight(1f)) {
                Text("User ID", color = settingsTitleInk, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                Text(
                    viewerId.ifBlank { "-" },
                    color = settingsSecondaryInk,
                    fontSize = 11.5.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            Box(
                Modifier
                    .clip(CircleShape)
                    .border(1.dp, BotanicalChrome.control(SubPageInk.PanelBorder, 0x3EC9A6BF, 0x43AAC8BE), CircleShape)
                    .clickable(enabled = viewerId.isNotBlank()) {
                        mirrorCopyText(context, viewerId, "User ID copied")
                    }
                    .padding(horizontal = 14.dp, vertical = 6.dp),
            ) {
                Text("Copy", color = SubPageInk.Zinc100, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
            }
        }
        SettingsStaticRow(
            glyph = "LSmartphone",
            title = "Session scope",
            caption = "Signed in on this device - your session and chats live on this install.",
            trailing = {
                SettingsStatusBadge(
                    if (viewerId.isNotBlank()) "ok" else "off",
                    if (viewerId.isNotBlank()) "Active" else "None",
                )
            },
        )
    }
}

// APPEARANCE

private fun themeDisplayName(theme: PulseUiTheme): String =
    botanicalAppearance(theme)?.title ?: theme.label

private val UI_THEMES = app.pulse.ui.PulseUiTheme.entries.map { theme ->
    val glyph = when (theme) {
        app.pulse.ui.PulseUiTheme.GLASS -> "LSparkles"
        app.pulse.ui.PulseUiTheme.KINETIC -> "LZap"
        app.pulse.ui.PulseUiTheme.MINIMAL -> "LFeather"
        app.pulse.ui.PulseUiTheme.DYNAMIC -> "LWandSparkles"
        app.pulse.ui.PulseUiTheme.AERO -> "LWind"
        app.pulse.ui.PulseUiTheme.SAKURA -> "LSparkles"
        app.pulse.ui.PulseUiTheme.BIRCH -> "LFeather"
        app.pulse.ui.PulseUiTheme.WINTER -> "LSnowCrystal"
    }
    Triple(theme.id, themeDisplayName(theme), glyph)
}

private val THEME_DETAIL = app.pulse.ui.PulseUiTheme.entries.associate { it.id to it.appearanceDetail }

private val NAV_STYLES: List<Pair<PulseNavStyle, Triple<String, String, String>>> = listOf(
    PulseNavStyle.CAPSULE to Triple("Floating Capsule", "LComponent", "bottom"),
    PulseNavStyle.FLOATING_TOP to Triple("Floating Top Nav", "LPanelTop", "top"),
    PulseNavStyle.FLOATING_DOCK to Triple("Floating Dock", "LAppWindow", "bottom"),
    PulseNavStyle.PILL to Triple("Pill Navigation", "LPill", "bottom"),
    PulseNavStyle.BOTTOM_BAR to Triple("Bottom Bar", "LPanelBottom", "bottom"),
    PulseNavStyle.TAB_BAR to Triple("Tab Bar", "LColumns3", "bottom"),
    PulseNavStyle.FLOATING_TAB_BAR to Triple("Floating Tab Bar", "LSquareStack", "bottom"),
    PulseNavStyle.COMMAND_BAR to Triple("Command Bar", "LCommand", "top"),
    PulseNavStyle.RAIL to Triple("Navigation Rail", "LPanelLeft", "side"),
    PulseNavStyle.ISLAND to Triple("Island Navigation", "LCircleEllipsis", "bottom"),
    PulseNavStyle.RADIAL to Triple("Radial Navigation", "LRadar", "overlay"),
    PulseNavStyle.GESTURE to Triple("Gesture Navigation", "LHand", "bottom"),
    PulseNavStyle.CONTEXTUAL_DOCK to Triple("Contextual Dock", "LWorkflow", "bottom"),
)

private val NAV_HINTS = mapOf(
    PulseNavStyle.CAPSULE to "Detached glass capsule dock - the default",
    PulseNavStyle.FLOATING_TOP to "Capsule bar floating beneath the top edge",
    PulseNavStyle.FLOATING_DOCK to "Desktop-style dock with magnifying icons",
    PulseNavStyle.PILL to "Single segmented pill with sliding fill",
    PulseNavStyle.BOTTOM_BAR to "Classic edge-to-edge bottom bar",
    PulseNavStyle.TAB_BAR to "iOS-style tab bar with tinted squircles",
    PulseNavStyle.FLOATING_TAB_BAR to "Detached card, elevated active tab",
    PulseNavStyle.COMMAND_BAR to "Compact text command strip with search",
    PulseNavStyle.RAIL to "Persistent vertical side rail",
    PulseNavStyle.ISLAND to "Dynamic-island pill that expands on tap",
    PulseNavStyle.RADIAL to "FAB fanning destinations in an arc",
    PulseNavStyle.GESTURE to "Edge swipes + gesture pill quick switcher",
    PulseNavStyle.CONTEXTUAL_DOCK to "Dock that adapts to the active tab",
)

@Composable
private fun AppearanceSection(
    darkOverride: String,
    uiTheme: String,
    appearanceSaveFailed: Boolean,
    animationIntensity:String,
    motionSaveFailed:Boolean,
    onIntensity:(String)->Unit,
    fxMode: String,
    onColorMode: (String) -> Unit,
    onFxMode: (String) -> Unit,
    // R91 - the picker popups hoisted to the overlay root; the rows only
    // request which menu to open (web settings-screen.tsx:2020).
    onMenu: (String) -> Unit,
    onRestoreAppearance: () -> Unit,
) {
    val themeMeta = UI_THEMES.firstOrNull { it.first == uiTheme } ?: UI_THEMES[0]
    SettingsGroup("Color mode") {
        SettingsPickerBlock(
            glyph = when (darkOverride) {
                "light" -> "LSun"
                "dark" -> "LMoon"
                else -> "LMonitor"
            },
            title = "Light / dark",
            caption = "System follows your device setting.",
        ) {
            SettingsPillPicker(
                value = darkOverride,
                options = listOf("light" to "Light", "dark" to "Dark", "system" to "System"),
                glyphFor = { id -> when (id) { "light" -> "LSun"; "dark" -> "LMoon"; else -> "LMonitor" } },
                onChange = onColorMode,
            )
        }
    }

    SettingsGroup("Animation intensity") {
        SettingsPickerBlock(glyph="LSparkles",title="Motion on this device",
            caption="Gentle softens message motion. Still stops decorative animation. Reduce motion always takes priority."){
            SettingsPillPicker(value=animationIntensity,options=listOf("standard" to "Full","gentle" to "Gentle","still" to "Still"),
                glyphFor={ "LSparkles" },onChange=onIntensity)
        }
        app.pulse.ui.SettingsMotionStudy(animationIntensity, BotanicalChrome.accent)
        if(motionSaveFailed)Text("Couldn't save motion. Your previous choice is still active.",color=SubPageInk.Rose400,fontSize=12.sp)
    }

    SettingsGroup("App theme") {
        SettingsPickerRow(
            glyph = themeMeta.third,
            title = "App appearance",
            caption = THEME_DETAIL[themeMeta.first] ?: "",
            value = themeMeta.second,
            onClick = { onMenu("ui-theme") },
        )
        if (appearanceSaveFailed) {
            Text(
                "Couldn't save the theme. Your previous choice is still active.",
                color = SubPageInk.Rose400,
                fontSize = 12.sp,
                modifier = Modifier.padding(8.dp),
            )
        }
        if (uiTheme != PulseUiTheme.GLASS.id) {
            androidx.compose.material3.TextButton(onClick = onRestoreAppearance) {
                Text("Restore Autumn", color = BotanicalChrome.accent)
            }
        }
        SettingsFooterNote(
            "App appearance is saved on this device. It does not change your per-chat wallpapers.",
        )
    }

    SettingsGroup("Navigation") {
        SettingsFooterNote("Chats, Calls, Updates and Explore are in the capsule. Profile is the separate button.")
    }

    SettingsGroup("Ambient field") {
        SettingsPickerBlock(
            glyph = "LSparkles",
            title = "WebGL ambience",
            caption = "A living GPU shader field behind every surface - pauses when hidden, honors reduced motion.",
        ) {
            SettingsPillPicker(
                value = fxMode,
                options = listOf(
                    "off" to "Off",
                    "aurora" to "Aurora",
                    "caustics" to "Caustics",
                    "mesh" to "Mesh",
                    "stars" to "Stars",
                    "liquid" to "Liquid",
                ),
                glyphFor = { id ->
                    when (id) {
                        "off" -> "LCircleSlash"
                        "aurora" -> "LSparkles"
                        "caustics" -> "LWaves"
                        "mesh" -> "LBlend"
                        "stars" -> "LStar"
                        "liquid" -> "LDroplet"
                        else -> null
                    }
                },
                onChange = onFxMode,
            )
        }
        SettingsFooterNote(
            "Six realtime shader modes - off keeps the DOM particle layer instead. Each mode is a different ambient world: aurora bands, glass caustics, gradient mesh, star drift, liquid metaballs.",
        )
    }
}

// CHAT

private data class MirrorWallpaper(val id: String, val label: String, val colors: List<Color>)

private val WALLPAPERS = listOf(
    MirrorWallpaper("none", "None", listOf(Color(0xFF27272A), Color(0xFF1F1F23))),
    MirrorWallpaper("aurora", "Aurora", listOf(Color(0xFF064E3B), Color(0xFF042F2E), Color(0xFF047857))),
    MirrorWallpaper("dusk", "Dusk", listOf(Color(0xFF451A03), Color(0xFF4C0519), Color(0xFF27272A))),
    MirrorWallpaper("forest", "Forest", listOf(Color(0xFF052E16), Color(0xFF064E3B), Color(0xFF15803D))),
    MirrorWallpaper("mono", "Mono", listOf(Color(0xFF3F3F46), Color(0xFF18181B))),
)

@Composable
private fun SettingsWallpaperRail(selectedId: String?, onSelect: (String) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val density = androidx.compose.ui.platform.LocalDensity.current
        val labelWidths = WALLPAPERS.map { settingsIntrinsicLine(it.label, 10.sp, FontWeight.SemiBold) }
        val gap = authoredChromeDp(8f)
        val artWidth = ((maxWidth - gap * (WALLPAPERS.size - 1)) / WALLPAPERS.size)
            .coerceIn(authoredChromeDp(48f), authoredChromeDp(60f))
        val cellWidth = with(density) { maxOf(48.dp, artWidth, (labelWidths.maxOrNull() ?: 0).toDp()) }
        Row(
            Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(bottom = authoredChromeDp(6f)),
            horizontalArrangement = Arrangement.spacedBy(gap),
        ) {
            for (w in WALLPAPERS) {
                val selected = selectedId == w.id
                Column(
                    Modifier.width(cellWidth).heightIn(min = 48.dp).clickable { onSelect(w.id) },
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                Box(
                    Modifier
                        .width(artWidth)
                        .height(authoredChromeDp(52f))
                        .clip(RoundedCornerShape(authoredChromeDp(10f)))
                        .background(Brush.linearGradient(w.colors))
                        .border(
                            authoredChromeDp(1f),
                            if (selected) BotanicalChrome.accent else BotanicalChrome.border,
                            RoundedCornerShape(authoredChromeDp(10f)),
                        ),
                    contentAlignment = Alignment.Center,
                ) {
                    if (selected) {
                        Box(
                            Modifier.size(authoredChromeDp(24f)).clip(CircleShape).background(BotanicalChrome.accent),
                            contentAlignment = Alignment.Center,
                        ) {
                            MirrorLucideIcon("LCheck", tint = app.pulse.ui.pulseInkOnAccent(BotanicalChrome.accent), modifier = Modifier.size(authoredChromeDp(14f)))
                        }
                    }
                }
                    Spacer(Modifier.height(authoredChromeDp(4f)))
                    Text(
                        w.label,
                        color = if (selected) BotanicalChrome.accent else settingsSecondaryInk,
                        fontSize = 10.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
        }
    }
}

@Composable
private fun ChatSection(
    repository: app.pulse.domain.repository.PulseRepository,
    owner: String?,
    prefs: ResolvedPrefs,
    listFilter: String,
    localRecovery: @Composable () -> Unit,
    onPrefs: (WirePulsePrefs) -> Unit,
    onListFilter: (String) -> Unit,
) {
    SettingsGroup("Disappearing messages") {
        app.pulse.feature.settings.RoomTimerSettingsEntry(repository, owner)
    }
    SettingsGroup("Message look") {
        SettingsPickerBlock(
            glyph = "LImage",
            title = "Chat wallpaper",
            caption = "Background behind every chat room - currently ${
                WALLPAPERS.firstOrNull { it.id == prefs.wallpaper }?.label ?: "None"
            }.",
        ) {
            SettingsWallpaperRail(selectedId = prefs.wallpaper) { onPrefs(WirePulsePrefs(wallpaper = it)) }
        }
        SettingsPickerBlock(glyph = "LMessagesSquare", title = "Bubble corners", caption = "Corner radius of message bubbles.") {
            SettingsPillPicker(
                value = prefs.bubbleRadius,
                options = listOf("md" to "Medium", "lg" to "Large", "pill" to "Pill"),
                onChange = { onPrefs(WirePulsePrefs(bubbleRadius = it)) },
            )
        }
        SettingsPickerBlock(glyph = "LColumns3", title = "Message density", caption = "Row spacing in the message list.") {
            SettingsPillPicker(
                value = prefs.density,
                options = listOf("cozy" to "Cozy", "compact" to "Compact"),
                onChange = { onPrefs(WirePulsePrefs(density = it)) },
            )
        }
    }

    val gestureContext = androidx.compose.ui.platform.LocalContext.current
    val magicGestures by MagicGestureDeviceSettings.observe()
    val pendingWhisperline by repository.observePendingWhisperlineSetting().collectAsState(initial = false)
    SettingsGroup("Whisperline") {
        SettingsToggleRow(glyph = "LMessageCircle", title = "Allow incoming Whisperline",
            description = "Allow new Whisperline notes in direct chats after the server confirms your setting. This does not change notes already sent.",
            checked = prefs.allowWhisperline,
            onCheckedChange = { onPrefs(WirePulsePrefs(allowWhisperline = it)) })
        if (pendingWhisperline) {
            SettingsFooterNote("Your Whisperline setting is waiting for server confirmation.")
        }
    }
    SettingsGroup("Magic Gesture") {
        SettingsToggleRow(glyph = "LAccessibility", title = "Swipe to reveal",
            description = "Swipe across covered Magic messages.",
            checked = magicGestures.swipe,
            onCheckedChange = { MagicGestureDeviceSettings.setSwipe(gestureContext, it) })
        SettingsToggleRow(glyph = "LSmartphone", title = "Shake to reveal",
            description = "Show the shake option on covered Magic messages on this device.",
            checked = magicGestures.shake,
            onCheckedChange = { MagicGestureDeviceSettings.setShake(gestureContext, it) })
        SettingsToggleRow(glyph = "LMic", title = "Blow to reveal",
            description = "Show the microphone option. It listens only after you arm it.",
            checked = magicGestures.blow,
            onCheckedChange = { MagicGestureDeviceSettings.setBlow(gestureContext, it) })
        SettingsPickerBlock(glyph = "LAccessibility", title = "Swipe and shake strength", caption = "Does not affect tap or the microphone.") {
            SettingsPillPicker(value = magicGestures.sensitivity.wire, options = listOf("light" to "Light", "standard" to "Standard", "firm" to "Firm"),
                onChange = { MagicGestureDeviceSettings.setSensitivity(gestureContext, MagicGestureSensitivity.from(it)) })
        }
        app.pulse.ui.media.MagicGestureSwipePractice(Modifier.padding(horizontal = 12.dp, vertical = 8.dp))
        SettingsFooterNote("Tap always works. These controls stay on this device.")
    }

    SettingsGroup("Chats list") {
        SettingsPickerBlock(glyph = "LEye", title = "Default list filter", caption = "Applied to the Chats tab when you open it.") {
            SettingsPillPicker(
                value = listFilter,
                options = listOf("all" to "All", "unread" to "Unread", "groups" to "Groups"),
                onChange = onListFilter,
            )
        }
    }

    localRecovery()
}

// NOTIFICATIONS

@Composable
private fun NotificationsSection(
    repository: PulseRepository,
    owner: String,
    prefs: ResolvedPrefs,
    soundOn: Boolean,
    hapticsOn: Boolean,
    style: MessageAlertStyle,
    saveFailed: Boolean,
    onPack: (MessageSoundPack) -> Unit,
    onVibration: (MessageVibration) -> Unit,
    quietHoursOn: Boolean,
    quietStart: String,
    quietEnd: String,
    quietNow: Boolean,
    onSoundOn: (Boolean) -> Unit,
    onPrefs: (WirePulsePrefs) -> Unit,
    onQuietOn: (Boolean) -> Unit,
    onQuietStart: (String) -> Unit,
    onQuietEnd: (String) -> Unit,
) {
    SettingsGroup("Alerts") {
        SettingsToggleRow(
            glyph = "LVolume2",
            title = "Incoming sound",
            description = "Master ding for new messages on this device.",
            checked = soundOn,
            onCheckedChange = onSoundOn,
        )
        SettingsToggleRow(
            glyph = "LEye",
            title = "Message previews",
            description = "Show message text in notification banners.",
            checked = prefs.notifPreviews,
            onCheckedChange = { onPrefs(WirePulsePrefs(notifPreviews = it)) },
        )
        SettingsToggleRow(
            glyph = "LBell",
            title = "Message pop",
            description = "Per-account pop sound for incoming messages.",
            checked = prefs.notifSound,
            onCheckedChange = { onPrefs(WirePulsePrefs(notifSound = it)) },
        )
        SettingsToggleRow(
            glyph = "LSmartphone",
            title = "Vibration",
            description = "Buzz on incoming messages, where the device supports it.",
            checked = prefs.notifVibrate,
            onCheckedChange = { onPrefs(WirePulsePrefs(notifVibrate = it)) },
        )
        SettingsPickerBlock("LVolume2", "Sound packs", "For message alerts on this device. Android notification settings can override this.") {
            SettingsPillPicker(value = style.sound.id, options = MessageSoundPack.entries.map { it.id to it.title },
                glyphFor = { "LVolume2" }, onChange = { onPack(MessageSoundPack.read(it)) })
        }
        SettingsPickerBlock("LSmartphone", "Vibration patterns", "Used when message vibration and device haptics are on.") {
            SettingsPillPicker(value = style.vibration.id, options = MessageVibration.entries.map { it.id to it.title },
                glyphFor = { "LSmartphone" }, onChange = { onVibration(MessageVibration.read(it)) })
        }
        if (saveFailed) Text("Couldn't save the alert preference.", color = SubPageInk.Rose400, fontSize = 12.sp)
        RemotePushRow()
    }

    SettingsGroup("Priority contacts") {
        NativePriorityContactsPanel(repository, owner, Modifier.padding(horizontal = 12.dp))
    }

    SettingsGroup("Quiet hours") {
        val push by PulsePushStatus.changes.collectAsState()
        SettingsToggleRow(
            glyph = "LMoonStar",
            title = "Quiet hours",
            description = "Silence sounds and vibration inside the window.",
            checked = quietHoursOn,
            onCheckedChange = onQuietOn,
        )
        if (quietHoursOn) {
            SettingsQuietTimePair(quietStart, quietEnd, onQuietStart, onQuietEnd)
            SettingsStaticRow(
                glyph = "LMoonStar",
                title = "Window status",
                caption = "$quietStart - $quietEnd - overnight windows are supported.",
                trailing = { SettingsStatusBadge(if (quietNow) "warn" else "info", if (quietNow) "Active now" else "Idle") },
            )
        }
        app.pulse.feature.settings.QuietHoursInspector(quietHoursOn, quietStart, quietEnd, Modifier.padding(horizontal = 12.dp))
        SettingsStaticRow(
            glyph = "LMoonStar",
            title = "Background push policy",
            caption = PulsePushStatus.quietPolicyNote(push, quietHoursOn, quietStart, quietEnd),
        )
    }

    val previewSound=soundOn&&prefs.notifSound
    val previewVibration=hapticsOn&&prefs.notifVibrate
    val previewBlocked=when{
        prefs.presenceMode=="dnd"->"Do Not Disturb is on."
        quietNow->"Quiet hours are active."
        !previewSound&&!previewVibration->"Turn on message sound or vibration to preview an alert."
        else->null
    }
    SettingsGroup("Alert preview") {
        val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
        val phase by lifecycle.currentStateFlow.collectAsState()
        val active = phase == androidx.lifecycle.Lifecycle.State.RESUMED
        val motion = active && !app.pulse.ui.LocalPulseReducedMotion.current && !app.pulse.ui.PulseMotionGate.quiet
        val gentle = app.pulse.ui.LocalPulseGentleMotion.current
        var preview by remember(style, previewBlocked, previewVibration, motion, gentle) { mutableStateOf(0L) }
        val cue = remember(style, previewBlocked, previewVibration, motion, gentle) {
            androidx.compose.animation.core.Animatable(1f)
        }
        LaunchedEffect(preview, cue) {
            if (preview != 0L && previewVibration && motion && previewBlocked == null) {
                cue.snapTo(0f)
                cue.animateTo(1f, androidx.compose.animation.core.tween(320, easing = androidx.compose.animation.core.LinearEasing))
            } else cue.snapTo(1f)
        }
        Column(Modifier.padding(horizontal = 12.dp, vertical = 12.dp)) {
            Box(
                Modifier
                    .fillMaxWidth()
                    .heightIn(min = 48.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .background(if(previewBlocked==null)BotanicalChrome.accent.copy(alpha=0.10f) else BotanicalChrome.field)
                    .border(1.dp, BotanicalChrome.border, RoundedCornerShape(12.dp))
                    .clickable(role=Role.Button,enabled=previewBlocked==null && active) {
                        if (lifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED &&
                            prefs.presenceMode!="dnd"&&!isQuietHoursNow(quietHoursOn,quietStart,quietEnd)){
                            PreviewAlertHook.playPreview(previewSound,previewVibration,style)
                            preview++
                        }
                    }
                    .padding(horizontal = 10.dp, vertical = 6.dp),
                contentAlignment = Alignment.Center,
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    val ink=if(previewBlocked==null)BotanicalChrome.accent else BotanicalChrome.muted
                    MirrorLucideIcon("LPlay",tint=ink,modifier=Modifier.size(16.dp))
                    Text(
                        "Preview alert",
                        color = ink,
                        fontSize = 14.sp,
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
            if (previewSound) Text("Sound: ${style.sound.title}", color = settingsSecondaryInk,
                style = MaterialTheme.typography.labelSmall, modifier = Modifier.padding(top = 7.dp))
            if (previewVibration) {
                Text("Vibration pattern: ${style.vibration.title}", color = settingsSecondaryInk,
                    style = MaterialTheme.typography.labelSmall, modifier = Modifier.padding(top = 7.dp))
                AlertVibrationTrace(style.vibration, cue, motion && previewBlocked == null, gentle, BotanicalChrome.accent)
            }
            Text(
                previewBlocked ?: "Uses the selected sound and vibration. Device notification settings still apply.",
                color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7),
                fontSize = 11.5.sp,
                lineHeight = 16.sp,
                modifier = Modifier.padding(top = 6.dp),
            )
        }
    }
}

/** The bars are the actual local vibration waveform, not a playback receipt. */
@Composable
private fun AlertVibrationTrace(
    pattern: MessageVibration, cue: androidx.compose.animation.core.Animatable<Float, *>,
    animate: Boolean, gentle: Boolean, ink: Color,
) {
    val waveform = remember(pattern) { pattern.waveform() }
    androidx.compose.foundation.Canvas(Modifier.fillMaxWidth().height(22.dp)) {
        val y = size.height / 2f
        val pad = 5.dp.toPx()
        val width = (size.width - 2 * pad).coerceAtLeast(0f)
        if (width <= 0f) return@Canvas
        fun point(ms: Float, vertical: Float = y) =
            androidx.compose.ui.geometry.Offset(pad + width * (ms / 320f).coerceIn(0f, 1f), vertical)
        drawLine(ink.copy(alpha = .33f), point(0f), point(320f), 1.dp.toPx())
        for (ms in listOf(0f, 80f, 160f, 240f, 320f)) {
            drawLine(ink.copy(alpha = .38f), point(ms, y + 3.dp.toPx()), point(ms, y + 6.dp.toPx()), 1.dp.toPx())
        }
        val t = if (animate) cue.value else 1f
        val elapsed = t * 320f
        var start = 0f
        waveform.forEachIndexed { index, duration ->
            val end = start + duration
            if (index % 2 == 1 && duration > 0) {
                drawLine(ink.copy(alpha = .66f), point(start), point(end), 3.dp.toPx(),
                    androidx.compose.ui.graphics.StrokeCap.Round)
                if (t in 0f..0.999f && elapsed in start..end) drawLine(Color.White.copy(alpha = .68f),
                    point(start), point(if (gentle) end else elapsed), 2.dp.toPx(), androidx.compose.ui.graphics.StrokeCap.Round)
            }
            start = end
        }
    }
}

/** Device permission and transport readiness are distinct, not a delivery guarantee. */
@Composable
private fun RemotePushRow() {
    val context = LocalContext.current
    val lifecycle by androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle.currentStateFlow.collectAsState()
    val push by PulsePushStatus.changes.collectAsState()
    val allowed = remember(context, lifecycle) {
        androidx.core.app.NotificationManagerCompat.from(context).areNotificationsEnabled()
    }
    var handoffFailed by remember { mutableStateOf(false) }
    val caption = when {
        !allowed -> "Android has turned off notifications for this app."
        !push.armed -> "Remote push is not configured in this build."
        !push.viewerBound -> "Sign in to connect this device to your account."
        !push.hasToken -> "Waiting for the device notification token."
        push.registrationUnconfirmed -> "The gateway did not confirm registration. Re-check when you’re online."
        push.registrationConfirmed -> "The gateway registered this device. Android settings still control delivery."
        else -> "The device token is ready. Waiting for the gateway to confirm registration."
    }
    val label = when {
        !allowed -> "Blocked"
        !push.armed -> "Off"
        push.registrationConfirmed -> "Registered"
        else -> "Pending"
    }
    SettingsStaticRow(
        glyph = "LBellRing",
        title = "Remote push",
        caption = caption,
        trailing = { SettingsStatusBadge(when (label) {
            "Blocked", "Off" -> "off"
            "Pending" -> "warn"
            else -> "info"
        }, label) },
    )
    if (!allowed || push.armed) {
        androidx.compose.material3.TextButton(
            modifier = Modifier.heightIn(min = 48.dp).padding(horizontal = 12.dp),
            onClick = {
                if (!allowed) {
                    val intent = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                            .putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
                    } else {
                        Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            android.net.Uri.fromParts("package", context.packageName, null))
                    }
                    handoffFailed = runCatching { context.startActivity(intent) }.isFailure
                } else {
                    handoffFailed = false
                    PulsePushStatus.requestResync()
                }
            },
        ) {
            Text(if (allowed) "Re-check remote push" else "Open notification settings", color = BotanicalChrome.accent)
        }
    }
    if (handoffFailed && !allowed) {
        Text("Open Android Settings to allow notifications.", color = settingsSecondaryInk,
            modifier = Modifier.padding(horizontal = 12.dp), fontSize = 12.sp)
    }
}

/** Native clock picker: only a confirmed, valid time reaches persisted preferences. */
@Composable
private fun SettingsQuietTimePair(quietStart: String, quietEnd: String, onQuietStart: (String) -> Unit, onQuietEnd: (String) -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(8f))) {
        val fromLabel = settingsIntrinsicLine("From", 12.sp)
        val untilLabel = settingsIntrinsicLine("Until", 12.sp)
        val fromValue = settingsIntrinsicLine(quietStart, 14.sp, FontWeight.SemiBold)
        val untilValue = settingsIntrinsicLine(quietEnd, 14.sp, FontWeight.SemiBold)
        val density = androidx.compose.ui.platform.LocalDensity.current
        val opticalOverhead = authoredChromeDp(48f)
        val paintedGap = authoredChromeDp(12f)
        val fit = with(density) {
            val cell = maxOf(48.dp.roundToPx(), maxOf(fromLabel, untilLabel, fromValue, untilValue) + opticalOverhead.roundToPx())
            maxWidth.roundToPx() >= cell * 2 + paintedGap.roundToPx()
        }
        if (!fit) {
            Column(verticalArrangement = Arrangement.spacedBy(authoredChromeDp(8f))) {
                QuietTimeField("From", quietStart, onQuietStart, Modifier.fillMaxWidth())
                QuietTimeField("Until", quietEnd, onQuietEnd, Modifier.fillMaxWidth())
            }
        } else {
            Row(horizontalArrangement = Arrangement.spacedBy(paintedGap)) {
                QuietTimeField("From", quietStart, onQuietStart, Modifier.weight(1f))
                QuietTimeField("Until", quietEnd, onQuietEnd, Modifier.weight(1f))
            }
        }
    }
}

@Composable
private fun QuietTimeField(label: String, value: String, onChange: (String) -> Unit, modifier: Modifier = Modifier) {
    val context = LocalContext.current
    var dialog by remember(context) { mutableStateOf<android.app.TimePickerDialog?>(null) }
    DisposableEffect(context) {
        onDispose { dialog?.dismiss() }
    }
    val shape = RoundedCornerShape(authoredChromeDp(12f))
    Row(
        modifier
            .heightIn(min = 48.dp)
            .clip(shape)
            .background(BotanicalChrome.composerField)
            .border(authoredChromeDp(1f), BotanicalChrome.composerRim, shape)
            .clickable(role = Role.Button) {
                if (dialog?.isShowing != true) {
                    val hour = value.substringBefore(':').toIntOrNull()?.coerceIn(0, 23) ?: 0
                    val minute = value.substringAfter(':').toIntOrNull()?.coerceIn(0, 59) ?: 0
                    val picker = android.app.TimePickerDialog(context, { _, h, m ->
                        onChange(String.format(java.util.Locale.ROOT, "%02d:%02d", h, m))
                    }, hour, minute, android.text.format.DateFormat.is24HourFormat(context))
                    picker.setOnDismissListener { dialog = null }
                    dialog = picker
                    picker.show()
                }
            }
            .padding(horizontal = authoredChromeDp(12f), vertical = authoredChromeDp(8f)),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
    ) {
        Column(Modifier.weight(1f)) {
            Text(label, color = settingsSecondaryInk, fontSize = 12.sp)
            Text(value, color = BotanicalChrome.text, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
        }
        MirrorLucideIcon("LChevronDown", tint = BotanicalChrome.accent, modifier = Modifier.size(authoredChromeDp(16f)))
    }
}

// PRIVACY

@Composable
private fun PrivateAccountSetting(repository: PulseRepository, owner: String, connected: Boolean) {
    val epoch = repository.attachmentSessionKey()
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycleState by lifecycle.currentStateFlow.collectAsState()
    val foreground = lifecycleState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    // Rebind on return/reconnect instead of retaining a retired credential.
    val bound = remember(repository, owner, epoch, foreground, connected) {
        if (foreground && epoch != null && repository.viewerId == owner) repository.boundPrivateAccount() else null
    }
    val initial = app.pulse.domain.repository.PrivateAccountIntent()
    val source = remember(bound) { bound?.observePrivateAccountIntent() ?: kotlinx.coroutines.flow.flowOf(initial) }
    val prefsIntent by androidx.compose.runtime.key(bound) { source.collectAsState(initial = initial) }
    val actions = androidx.compose.runtime.rememberCoroutineScope()
    var refresh by remember(bound) { mutableStateOf(0) }
    var sending by remember(bound) { mutableStateOf(false) }
    var saveProblem by remember(bound) { mutableStateOf(false) }
    var confirmed by remember(bound, prefsIntent, refresh) { mutableStateOf<Boolean?>(null) }
    var readFailed by remember(bound, prefsIntent, refresh) { mutableStateOf(false) }
    fun current() = bound != null && epoch != null && repository.viewerId == owner &&
        bound.attachmentSessionKey() == epoch && lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)

    LaunchedEffect(bound, prefsIntent, refresh) {
        if (!current() || !prefsIntent.available) return@LaunchedEffect
        val result = bound?.readPrivateAccount(prefsIntent.observedRevision) ?: return@LaunchedEffect
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (current()) {
            confirmed = result.getOrNull()
            readFailed = result.isFailure
        }
    }

    val server = confirmed.takeIf { current() }
    val desired = prefsIntent.desired.takeIf { prefsIntent.available && current() }
    val lastConfirmed = when (server) {
        true -> "Last confirmed by server: private."
        false -> "Last confirmed by server: public."
        null -> if (readFailed) "The server could not confirm your privacy status." else "Privacy status is not yet confirmed."
    }
    val pending = when (desired) {
        true -> "Switching to private is awaiting server confirmation."
        false -> "Switching to public is awaiting server confirmation."
        null -> if (sending) "Saving your privacy choice…" else null
    }
    SettingsToggleRow(glyph = "LEye", title = "Private account",
        description = "Hide profile details and discovery listing outside accepted connections. Basic chat identity stays visible. " +
            listOfNotNull(pending, lastConfirmed).joinToString(" "),
        checked = desired ?: server ?: false,
        enabled = foreground && prefsIntent.available && !sending && (server != null || desired != null),
        onCheckedChange = { value ->
            if (!current() || sending) return@SettingsToggleRow
            val target = bound ?: return@SettingsToggleRow
            sending = true
            saveProblem = false
            actions.launch {
                try {
                    val result = target.updatePulsePrefs(WirePulsePrefs(privateAccount = value))
                    if (current()) {
                        saveProblem = result.exceptionOrNull() is app.pulse.domain.repository.SettingsPersistenceFailure
                    }
                } finally {
                    if (current()) sending = false
                }
            }
        })
    if (prefsIntent.superseded && desired == null && current()) {
        Text("A newer privacy choice replaced your last change.", color = SubPageInk.Amber400, fontSize = 12.sp)
    }
    if (saveProblem && current()) {
        Text("Could not save this privacy change. Please try again.", color = SubPageInk.Rose400, fontSize = 12.sp)
    }
    if (current()) {
        androidx.compose.material3.TextButton(onClick = { refresh++ }) {
            Text("Check privacy status", fontSize = 12.sp)
        }
    }
}

@Composable
private fun PrivacySection(
    repository: PulseRepository,
    prefs: ResolvedPrefs,
    viewerId: String,
    connected: Boolean,
    onOpenStoryAudience: () -> Unit,
    onPrefs: (WirePulsePrefs) -> Unit,
) {
    val ownerEpoch = repository.attachmentSessionKey()
    val blockedGateway = remember(repository, ownerEpoch) { repository.boundBlockedAccounts() }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    fun visible() = ownerEpoch != null && blockedGateway?.attachmentSessionKey() == ownerEpoch &&
        lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    var blocks by remember(repository, ownerEpoch) { mutableStateOf<List<BlockedAccount>>(emptyList()) }
    var loadingBlocks by remember(repository, ownerEpoch) { mutableStateOf(false) }
    var blocksLoaded by remember(repository, ownerEpoch) { mutableStateOf(false) }
    var blocksNext by remember(repository, ownerEpoch) { mutableStateOf<String?>(null) }
    var blockError by remember(repository, ownerEpoch) { mutableStateOf<String?>(null) }
    var showBlocked by remember(repository, ownerEpoch) { mutableStateOf(false) }
    var busyId by remember(repository, ownerEpoch) { mutableStateOf<String?>(null) }
    var unblockReview by remember(repository, ownerEpoch) { mutableStateOf<BlockedAccount?>(null) }
    val blockedFilter = app.pulse.feature.settings.rememberLoadedBlockedNameFilter(ownerEpoch)
    val matchingBlocks = remember(blocks, blockedFilter.term, ownerEpoch) { blocks.filter { blockedFilter.acceptsName(it.name) } }
    var readTicket by remember(repository, ownerEpoch) { mutableStateOf(java.util.UUID.randomUUID()) }
    var unblockTicket by remember(repository, ownerEpoch) { mutableStateOf(java.util.UUID.randomUUID()) }

    suspend fun reloadBlocks(cursor: String? = null) {
        val owned = blockedGateway ?: return
        if (!visible() || busyId != null || cursor != null && loadingBlocks || !showBlocked) return
        val ticket = java.util.UUID.randomUUID()
        readTicket = ticket; loadingBlocks = true
        try {
            val fresh = owned.blockedPage(cursor).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!visible() || !showBlocked || readTicket != ticket) return
            if (cursor != null) check(fresh.items.none { row -> blocks.any { it.id == row.id } }) { "The list changed." }
            blocks = if (cursor == null) fresh.items else blocks + fresh.items
            blocksNext = fresh.nextCursor; blocksLoaded = true; blockError = null
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (error: Exception) {
            if (visible() && readTicket == ticket)
                blockError = "Could not refresh blocked accounts. Please retry."
        } finally {
            if (visible() && readTicket == ticket) loadingBlocks = false
        }
    }
    LaunchedEffect(blockedGateway, showBlocked, lifecycle) {
        if (!showBlocked) {
            readTicket = java.util.UUID.randomUUID(); unblockTicket = java.util.UUID.randomUUID(); busyId = null; loadingBlocks = false; unblockReview = null
            blocks = emptyList(); blocksLoaded = false; blocksNext = null
        } else lifecycle.repeatOnLifecycle(androidx.lifecycle.Lifecycle.State.RESUMED) { reloadBlocks() }
    }
    DisposableEffect(blockedGateway, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                readTicket = java.util.UUID.randomUUID(); unblockTicket = java.util.UUID.randomUUID(); busyId = null; unblockReview = null; loadingBlocks = false
                blocks = emptyList(); blocksLoaded = false; blocksNext = null; blockError = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }

    val locationContext = LocalContext.current
    val locationAllowed by remember(locationContext) { ChatLocationPrivacy.state(locationContext) }.collectAsState()
    var locationSaveFailed by remember { mutableStateOf(false) }
    SettingsGroup("Location sharing") {
        SettingsToggleRow(glyph = "LMapPin", title = "Allow approximate location",
            description = "Off by default. A chat can find one approximate fix only when you ask. Sending always requires confirmation.",
            checked = locationAllowed,
            onCheckedChange = { locationSaveFailed = !ChatLocationPrivacy.setAllowed(locationContext, it) })
        if (locationSaveFailed) Text("Couldn’t change location sharing.", color = SubPageInk.Rose400, fontSize = 12.sp)
    }
    SettingsGroup("Story audience") {
        SettingsPickerRow(
            glyph = "LUsersRound", title = "Story audience & close friends",
            caption = "Set the default for new stories and manage your close friends list.",
            value = "Manage", onClick = onOpenStoryAudience,
        )
    }
    SettingsGroup("Visibility") {
        SettingsPickerBlock(
            glyph = "LEye",
            title = "Availability",
            caption = when (prefs.presenceMode) {
                "dnd" -> "Suppress incoming message alerts."
                "invisible" -> "Hide last seen, online presence and typing."
                "away" -> "Manually mark yourself away."
                else -> "Actual online presence depends on your connection and privacy."
            },
        ) {
            SettingsPillPicker(
                value = prefs.presenceMode,
                options = listOf("available" to "Available", "away" to "Away", "dnd" to "Do not disturb", "invisible" to "Invisible"),
                alwaysStack = true,
                onChange = { onPrefs(WirePulsePrefs(presenceMode = it)) },
            )
        }
        PrivateAccountSetting(repository, viewerId, connected)
        SettingsToggleRow(glyph="LEye",title="Story view receipts",description="Share new views with story authors. Views you make while this is off aren't sent to authors.",checked=prefs.storyViewReceipts,onCheckedChange={onPrefs(WirePulsePrefs(storyViewReceipts=it))})
        SettingsToggleRow(
            glyph = "LEye",
            title = "Last seen & online",
            description = "Let people see when you were last active or online.",
            checked = prefs.lastSeenVisible,
            onCheckedChange = { onPrefs(WirePulsePrefs(lastSeenVisible = it)) },
        )
        SettingsToggleRow(
            glyph = "LCheckCheck",
            title = "Read receipts",
            description = "Show others when you've read their messages.",
            checked = prefs.readReceipts,
            onCheckedChange = { onPrefs(WirePulsePrefs(readReceipts = it)) },
        )
        SettingsToggleRow(
            glyph = "LPenLine",
            title = "Typing indicator",
            description = "Show others when you're typing.",
            checked = prefs.typingVisible,
            onCheckedChange = { onPrefs(WirePulsePrefs(typingVisible = it)) },
        )
    }

    SettingsGroup("Safety") {
        Row(
            Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp)
                .clickable(role = Role.Button) { blockedFilter.forget(); unblockReview = null; showBlocked = !showBlocked }
                .semantics { stateDescription = if (showBlocked) "Expanded" else "Collapsed" }
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            SettingsIconTile("LBan")
            Column(Modifier.weight(1f)) {
                Text("Blocked accounts", color = BotanicalChrome.text, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                Text(
                    when {
                        !showBlocked && blockError != null -> "Could not confirm blocked accounts"
                        loadingBlocks -> "Loading…"
                        !blocksLoaded -> "Open to review blocked accounts"
                        blocks.isEmpty() -> "No blocked accounts"
                        blocks.size == 1 -> "1 account blocked"
                        else -> "${blocks.size} accounts blocked"
                    },
                    color = settingsSecondaryInk,
                    fontSize = 12.sp,
                )
            }
            MirrorLucideIcon(
                "LChevronDown",
                tint = settingsSecondaryInk,
                modifier = Modifier.size(16.dp).rotate(if (showBlocked) 180f else 0f),
            )
        }
        if (showBlocked) {
            blockError?.let { message ->
                Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)) {
                    Text(message, color = SubPageInk.Rose400, fontSize = 12.sp)
                    androidx.compose.material3.TextButton(enabled = busyId == null && !loadingBlocks,
                        onClick = { actionScope.launch { reloadBlocks() } }) {
                        Text("Retry list", color = BotanicalChrome.accent)
                    }
                }
            }
            if (loadingBlocks || (!blocksLoaded && blockError == null)) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    CircularProgressIndicator(Modifier.size(16.dp), color = BotanicalChrome.accent, strokeWidth = 2.dp)
                    Text("Loading blocked accounts…", color = settingsSecondaryInk, fontSize = 12.sp)
                }
            }
            if (blocks.isNotEmpty() && visible()) {
                app.pulse.feature.settings.LoadedBlockedFilterControls(blockedFilter, matchingBlocks.size, blocks.size,
                    blocksNext != null, editable = busyId == null, owns = { showBlocked && visible() },
                    onEdit = { unblockReview = null })
            }
            if (blocks.isEmpty() && blocksLoaded && !loadingBlocks && blockError == null) {
                Text(
                    "Nobody is blocked. Blocked accounts cannot message you in direct chats.",
                    color = settingsSecondaryInk,
                    fontSize = 12.sp,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 10.dp),
                )
            } else {
                for (account in if (visible()) matchingBlocks else emptyList()) {
                    BoxWithConstraints(
                        Modifier.fillMaxWidth().padding(horizontal = 8.dp, vertical = 4.dp)
                            .profileSeasonalPanel().padding(horizontal = 10.dp, vertical = 6.dp),
                    ) {
                        val nameWidth = settingsIntrinsicLine(account.name, 15.sp, FontWeight.SemiBold)
                        val actionWidth = settingsIntrinsicLine(if (busyId == account.id) "Unblocking…" else "Unblock",
                            14.sp, FontWeight.SemiBold)
                        val density = androidx.compose.ui.platform.LocalDensity.current
                        val large = with(density) {
                            val action = maxOf(48.dp.roundToPx(), actionWidth + 20.dp.roundToPx())
                            maxWidth.roundToPx() < nameWidth + action + 50.dp.roundToPx()
                        }
                        val identity: @Composable (Modifier) -> Unit = { modifier ->
                            Row(modifier, horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalAlignment = Alignment.CenterVertically) {
                                MirrorAvatar(
                                    name = account.name, color = account.color, isGroup = false, groupId = "",
                                    online = false, showPresence = false, sizeDp = 34, cornerDp = 17,
                                )
                                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                                    Text(account.name, color = BotanicalChrome.text, fontSize = 15.sp,
                                        fontWeight = FontWeight.SemiBold)
                                    val stamp = account.blockedAtIso?.let { iso ->
                                        runCatching { java.time.Instant.parse(iso) }.getOrNull()?.let {
                                            java.time.format.DateTimeFormatter.ofPattern("MMM d")
                                                .withZone(java.time.ZoneId.systemDefault()).format(it)
                                        }
                                    }
                                    Text(if (stamp != null) "Blocked $stamp" else "Blocked",
                                        color = settingsSecondaryInk, fontSize = 13.sp)
                                }
                            }
                        }
                        val action: @Composable () -> Unit = {
                            val name = account.name.ifBlank { "account" }
                            Box(
                                Modifier.heightIn(min = 48.dp).clip(RoundedCornerShape(12.dp))
                                    .background(BotanicalChrome.field)
                                    .clickable(
                                        enabled = busyId == null && !loadingBlocks && account.blockedAtIso != null,
                                        role = Role.Button,
                                        onClickLabel = "Unblock $name",
                                    ) {
                                        if (showBlocked && visible() && blockedFilter.acceptsName(account.name)) unblockReview = account
                                    }
                                    .padding(horizontal = 10.dp, vertical = 6.dp),
                                contentAlignment = Alignment.Center,
                            ) {
                                Text(if (busyId == account.id) "Unblocking…" else "Unblock",
                                    color = if (busyId == null) BotanicalChrome.accent else BotanicalChrome.muted,
                                    fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                            }
                        }
                        if (large) {
                            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                identity(Modifier.fillMaxWidth())
                                action()
                            }
                        } else {
                            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                identity(Modifier.weight(1f))
                                action()
                            }
                        }
                    }
                }
            }
        }
    }
    if (showBlocked && blocksNext != null) {
        androidx.compose.material3.TextButton(enabled = !loadingBlocks && busyId == null && blockError == null,
            onClick = { val next = blocksNext; if (next != null) actionScope.launch { reloadBlocks(next) } }
        ) { Text(if (loadingBlocks) "Loading…" else "Load more blocked accounts") }
    }
    unblockReview?.takeIf { selected -> showBlocked && visible() && matchingBlocks.any { it.id == selected.id && it.blockedAtIso == selected.blockedAtIso } }?.let { selected ->
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { unblockReview = null },
            title = { Text("Unblock ${selected.name}?") },
            text = { Text("This removes only the block you reviewed. It won’t restore an old connection.") },
            confirmButton = {
                androidx.compose.material3.TextButton(onClick = {
                    unblockReview = null
                    val owned = blockedGateway ?: return@TextButton
                    val stamp = selected.blockedAtIso ?: return@TextButton
                    if (!visible() || !showBlocked || !blockedFilter.acceptsName(selected.name) || busyId != null ||
                        blocks.none { it.id == selected.id && it.blockedAtIso == stamp }) return@TextButton
                    val mutation = java.util.UUID.randomUUID()
                    unblockTicket = mutation; busyId = selected.id
                    readTicket = java.util.UUID.randomUUID(); loadingBlocks = false
                    actionScope.launch {
                        var refresh = false
                        try {
                            if (!visible() || !showBlocked || unblockTicket != mutation) return@launch
                            owned.unblockReviewed(selected.id, stamp).getOrThrow()
                            kotlinx.coroutines.currentCoroutineContext().ensureActive()
                            if (!visible() || !showBlocked || unblockTicket != mutation) return@launch
                            blocks = blocks.filterNot { it.id == selected.id && it.blockedAtIso == stamp }; blocksNext = null; refresh = true
                            blockError = null
                        } catch (cancelled: kotlinx.coroutines.CancellationException) {
                            throw cancelled
                        } catch (_: Exception) {
                            if (visible() && showBlocked && unblockTicket == mutation)
                                blockError = "Unblock was not confirmed. Refresh the list before trying again."
                        } finally {
                            if (unblockTicket == mutation) {
                                busyId = null
                                if (refresh && visible() && showBlocked) reloadBlocks()
                            }
                        }
                    }
                }) { Text("Unblock") }
            },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { unblockReview = null }) { Text("Cancel") } },
        )
    }
    SettingsFooterNote(
        "These sync to your Pulse account and are enforced server-side - hidden last-seen also hides your online status, hidden typing ends the relay before it reaches anyone, and blocked accounts cannot DM you.",
    )
}

@Composable
private fun ConnectionsSection(repository: PulseRepository, onOpenStoryAudience: () -> Unit) {
    ConnectionSignalSettings(repository)
    ConnectionAutoAcceptSettings(repository)
    SettingsGroup("Circles") {
        SettingsPickerRow(
            glyph = "LUsersRound", title = "Story audience & close friends",
            caption = "Manage the accepted connections in your close friends circle.",
            value = "Manage", onClick = onOpenStoryAudience,
        )
    }
}

@Composable
private fun StoryAudienceSettingsDialog(repository: PulseRepository, owner: String, onDismiss: () -> Unit) {
    val shape = RoundedCornerShape(authoredChromeDp(20f))
    val pad = authoredChromeDp(12f)
    val hairline = authoredChromeDp(1f)
    val maxCap = authoredChromeDp(480f)
    val coreHeader = maxOf(48.dp, authoredChromeDp(48f))
    Dialog(onDismissRequest = onDismiss) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val preferred = minOf(maxHeight * .80f, maxCap)
            val floor = coreHeader + 48.dp + pad * 2
            val limit = minOf(maxHeight, maxOf(preferred, floor))
            val scrollWhole = settingsHeaderNeedsWholeScroll(limit - pad * 2, coreHeader, 48.dp)
            val scroll = rememberScrollState()
            Column(
                Modifier.fillMaxWidth()
                    .heightIn(max = limit).clip(shape).background(BotanicalChrome.sheet)
                    .border(hairline, BotanicalChrome.border, shape).padding(pad)
                    .then(if (scrollWhole) Modifier.verticalScroll(scroll) else Modifier),
            ) {
                Row(
                    Modifier.fillMaxWidth().heightIn(min = coreHeader),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(authoredChromeDp(8f)),
                ) {
                    SettingsIconTile("LUsersRound")
                    SettingsChromeHeading("Story audience & close friends", 16f, 20f, Modifier.weight(1f))
                    TextButton(onClick = onDismiss, modifier = Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)) {
                        Text("Close", color = BotanicalChrome.accent, fontSize = authoredChromeSp(14f),
                            lineHeight = authoredChromeSp(19f), maxLines = 1, softWrap = false)
                    }
                }
                Column(if (scrollWhole) Modifier else Modifier.weight(1f, fill = false).verticalScroll(scroll)) {
                    AnuxeveCirclesPanel(repository, owner, initiallyExpanded = true)
                }
            }
        }
    }
}

private data class AutoAcceptRuleReview(
    val rule: app.pulse.protocol.AnuxeveAutoAcceptEntryDto,
    val cursor: String,
    val scopeStamp: Long,
)

@Composable
private fun ConnectionAutoAcceptSettings(repository: PulseRepository) {
    val owner = repository.viewerId ?: return
    val epoch = repository.attachmentSessionKey() ?: return
    val bound = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    var expanded by remember(bound, epoch) { mutableStateOf(false) }
    var page by remember(bound, epoch) { mutableStateOf<app.pulse.protocol.AnuxeveAutoAcceptPageDto?>(null) }
    var cursors by remember(bound, epoch) { mutableStateOf(listOf("")) }
    val after = cursors.last()
    var reload by remember(bound, epoch) { mutableStateOf(0) }
    var loading by remember(bound, epoch) { mutableStateOf(false) }
    var saving by remember(bound, epoch) { mutableStateOf(false) }
    var review by remember(bound, epoch) { mutableStateOf<AutoAcceptRuleReview?>(null) }
    var error by remember(bound, epoch) { mutableStateOf<String?>(null) }
    var changeNotice by remember(bound, epoch) { mutableStateOf<String?>(null) }
    var foregroundStamp by remember(bound, epoch) { mutableStateOf(0L) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val ownerLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by ownerLifecycle.currentStateFlow.collectAsState()
    fun owns() = repository.viewerId == owner && bound.viewerId == owner &&
        repository.attachmentSessionKey() == epoch && bound.attachmentSessionKey() == epoch
    fun visible() = owns() && expanded && ownerLifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED
    fun current(request: AutoAcceptRuleReview) =
        visible() && request.scopeStamp == foregroundStamp && request.cursor == cursors.last()

    DisposableEffect(bound, epoch, ownerLifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++
                page = null; review = null; error = null; changeNotice = null; loading = false
            }
        }
        ownerLifecycle.addObserver(observer)
        onDispose { ownerLifecycle.removeObserver(observer) }
    }

    suspend fun refresh(cursor: String) {
        val stamp = foregroundStamp
        val answer = bound.anuxeveAutoAcceptRules(cursor)
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!visible() || saving || cursors.last() != cursor || stamp != foregroundStamp) return
        answer.fold(onSuccess = {
            page = it
            if (review?.rule?.let { reviewed -> it?.rules?.contains(reviewed) != true } == true) {
                review = null
                changeNotice = "That rule changed. Review its current state before making another change."
            }
            error = if (it == null) "Auto-accept management is unavailable on this server." else null
        }, onFailure = {
            page = null; review = null; error = "Couldn’t refresh auto-accept rules."
        })
    }

    LaunchedEffect(bound, epoch, expanded, after, reload, saving, lifecycle) {
        if (!visible() || saving || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED) return@LaunchedEffect
        bound.connectionRefreshes().takeWhile { owns() }.collect {
            loading = true
            try { refresh(after) } finally { if (owns()) loading = false }
            delay(1500)
        }
    }

    fun revoke(request: AutoAcceptRuleReview) {
        if (!current(request) || saving || loading || error != null || page?.rules?.contains(request.rule) != true) return
        saving = true; review = null; changeNotice = null
        scope.launch {
            try {
                val reviewedPage = bound.anuxeveAutoAcceptRules(request.cursor).getOrNull()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current(request)) return@launch
                if (reviewedPage == null) {
                    changeNotice = "Couldn’t recheck the rule. No change was sent."
                    return@launch
                }
                if (request.rule !in reviewedPage.rules) {
                    changeNotice = "That rule is no longer on this page or has changed. No change was sent."
                    return@launch
                }
                val result = bound.setAnuxeveAutoAcceptRule(
                    request.rule.peerId, "off", request.rule.revision, reviewedPage.operationVersion == 1,
                ) { current(request) }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (current(request)) {
                    val receipt = result.getOrNull()
                    changeNotice = if (receipt != null && receipt.signal == "off" &&
                        receipt.revision >= request.rule.revision) {
                        "Rule turned off."
                    } else {
                        "Turning off this rule wasn’t confirmed. Check the current rules before retrying."
                    }
                }
            } finally {
                if (owns()) {
                    page = null
                    loading = false
                    saving = false
                    reload++
                }
            }
        }
    }

    if (!owns()) return
    SettingsGroup("Auto-accept rules") {
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp)) {
            SettingsStaticRow(
                glyph = "LShieldCheck", title = "One-time approvals",
                caption = "Set up a rule from someone’s profile. It applies only to their next matching request and only you can see it.",
            )
            androidx.compose.material3.TextButton(enabled = !saving, onClick = {
                expanded = !expanded; page = null; cursors = listOf("")
                review = null; error = null; changeNotice = null
            }) {
                Text(if (expanded) "Hide active rules" else "Review active rules", color = BotanicalChrome.accent)
            }
            if (expanded && lifecycle == androidx.lifecycle.Lifecycle.State.RESUMED) {
                val headline = when {
                    saving -> "Checking the reviewed rule and waiting for confirmation…"
                    changeNotice != null -> changeNotice
                    loading || page == null && error == null -> "Checking rules…"
                    page?.rules?.isEmpty() == true && cursors.size == 1 -> "No active rules."
                    page?.rules?.isEmpty() == true -> "No rules remain on this page. Go back to check earlier rules."
                    else -> null
                }
                headline?.let {
                    Text(it, color = BotanicalChrome.muted, fontSize = 12.sp,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                }
                error?.let { Text(it, color = SubPageInk.Rose400, fontSize = 12.sp,
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
                if (!saving) page?.rules?.forEach { rule ->
                    androidx.compose.runtime.key(rule.peerId) {
                        Row(Modifier.fillMaxWidth().heightIn(min = 48.dp),
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalAlignment = Alignment.CenterVertically) {
                            SettingsIconTile("LShieldCheck", connectionSignal = rule.signal)
                            Column(Modifier.weight(1f)) {
                                Text(rule.name.ifBlank { rule.username }, color = BotanicalChrome.text)
                                Text("@${rule.username} · Next ${connectionSignalName(rule.signal)}",
                                    color = BotanicalChrome.muted, fontSize = 12.sp)
                            }
                            androidx.compose.material3.TextButton(
                                enabled = !loading && error == null,
                                onClick = {
                                    if (visible() && !loading && !saving && error == null && page?.rules?.contains(rule) == true) {
                                        review = AutoAcceptRuleReview(rule, cursors.last(), foregroundStamp)
                                    }
                                },
                            ) { Text("Review") }
                        }
                    }
                }
                review?.takeIf { current(it) }?.let { request ->
                    androidx.compose.material3.AlertDialog(
                        onDismissRequest = { review = null },
                        title = { Text("Turn off this rule?") },
                        text = {
                            val name = request.rule.name.ifBlank { request.rule.username }
                            Text("The next ${connectionSignalName(request.rule.signal)} from $name (@${request.rule.username}) won’t be accepted automatically once this change is confirmed.")
                        },
                        confirmButton = {
                            androidx.compose.material3.TextButton(
                                enabled = !saving && !loading && error == null && page?.rules?.contains(request.rule) == true,
                                onClick = { revoke(request) },
                            ) { Text("Turn off rule") }
                        },
                        dismissButton = {
                            androidx.compose.material3.TextButton(onClick = { review = null }) { Text("Keep rule") }
                        },
                    )
                }
                fun showPage(next: List<String>) {
                    if (!visible() || loading || saving || next == cursors) return
                    page = null; review = null; error = null; changeNotice = null; cursors = next
                }
                Column {
                    androidx.compose.material3.TextButton(enabled = !loading && !saving, onClick = {
                        if (visible() && !loading && !saving) {
                            page = null; review = null; error = null; changeNotice = null; reload++
                        }
                    }) { Text("Refresh rules") }
                    if (cursors.size > 1) androidx.compose.material3.TextButton(
                        enabled = !loading && !saving,
                        onClick = { showPage(cursors.dropLast(1)) },
                    ) { Text("Previous page") }
                    page?.nextCursor?.let { next ->
                        androidx.compose.material3.TextButton(
                            enabled = !loading && !saving && error == null,
                            onClick = { showPage(cursors + next) },
                        ) { Text("Next page") }
                    }
                }
            }
        }
    }
}

@Composable
private fun ConnectionSignalSettings(repository: PulseRepository) {
    val owner = repository.viewerId
    val epoch = repository.attachmentSessionKey()
    val bound = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    var receipt by remember(bound, owner, epoch) { mutableStateOf<app.pulse.protocol.AnuxeveConnectionPreferencesDto?>(null) }
    var error by remember(bound, owner, epoch) { mutableStateOf<String?>(null) }
    var unavailable by remember(bound, owner, epoch) { mutableStateOf(false) }
    var busy by remember(bound, owner, epoch) { mutableStateOf(false) }
    var pendingChange by remember(bound, owner, epoch) { mutableStateOf<String?>(null) }
    var retry by remember(bound, owner, epoch) { mutableStateOf(0) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    var foregroundStamp by remember(bound, owner, epoch) { mutableStateOf(0L) }
    val ownerLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val lifecycle by ownerLifecycle.currentStateFlow.collectAsState()
    fun isResumed() = ownerLifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    DisposableEffect(bound, owner, epoch, ownerLifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foregroundStamp++
                receipt = null; error = null; unavailable = false; pendingChange = null
            }
        }
        ownerLifecycle.addObserver(observer)
        onDispose { ownerLifecycle.removeObserver(observer) }
    }
    fun owns() = owner != null && epoch != null && repository.viewerId == owner &&
        repository.attachmentSessionKey() == epoch && bound.viewerId == owner
    suspend fun load() {
        val stamp = foregroundStamp
        val result = bound.anuxeveConnectionPreferences()
        kotlinx.coroutines.currentCoroutineContext().ensureActive()
        if (!owns() || !isResumed() || stamp != foregroundStamp) return
        result.fold(
            onSuccess = { observed ->
                if (observed == null || observed.revision >= (receipt?.revision ?: -1)) {
                    receipt = observed; unavailable = observed == null; error = null
                }
            },
            onFailure = { error = "Could not check the preference." },
        )
    }
    LaunchedEffect(bound, owner, epoch, retry, lifecycle) {
        if (!owns() || lifecycle != androidx.lifecycle.Lifecycle.State.RESUMED) return@LaunchedEffect
        bound.connectionRefreshes().takeWhile { owns() }.collect {
            if (!busy) {
                busy = true
                try { load() } finally { if (owns()) busy = false }
            }
            delay(1500)
        }
    }
    fun save(saved: app.pulse.protocol.AnuxeveConnectionPreferencesDto, preferred: String? = null, spark: Boolean? = null, flare: Boolean? = null, limit: Int? = null) {
        if (!owns() || !isResumed() || busy || error != null ||
            receipt?.revision != saved.revision ||
            (spark != null && saved.acceptsSpark == null) ||
            (flare != null && saved.acceptsFlare == null) ||
            (limit != null && saved.connectionLimit == null) ||
            saved.matches(preferred, spark, flare, limit)) return
        val stamp = foregroundStamp
        busy = true
        pendingChange = when {
            spark != null -> "Spark requests"
            flare != null -> "Flare requests"
            preferred != null -> "Preferred request"
            else -> "Connection limit"
        }
        scope.launch {
            try {
                if (!owns() || !isResumed() || stamp != foregroundStamp) return@launch
                val result=bound.setAnuxeveConnectionPreferences(saved.revision,preferred,spark,flare,limit,saved.operationVersion==1){
                    owns()&&isResumed()&&stamp==foregroundStamp
                }
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (owns() && isResumed() && stamp == foregroundStamp) {
                    val accepted = result.getOrNull()
                    if (accepted != null) receipt = accepted
                    else {
                        load()
                        if(owns()&&isResumed()&&stamp==foregroundStamp) {
                            error = "Change not confirmed. Refresh before trying again."
                        }
                    }
                }
            } finally {
                if (owns()) {
                    pendingChange = null
                    busy = false
                    if (stamp != foregroundStamp) retry++
                }
            }
        }
    }
    if (!owns()) return
    SettingsGroup("Connections") {
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp)) {
            Text("Preferred request", color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
            Text("Shown first when you connect from a profile. This is private and does not send anything.", color = BotanicalChrome.muted, fontSize = 12.sp)
            if (busy) {
                Text(pendingChange?.let { "$it: waiting for server confirmation." } ?: "Checking preferences…",
                    modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                    color = BotanicalChrome.muted, fontSize = 12.sp)
            }
            receipt?.let { saved ->
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("spark" to "Spark", "flare" to "Flare").forEach { (kind, label) ->
                        androidx.compose.material3.FilterChip(
                            selected = saved.preferredSignal == kind,
                            enabled = !busy && error == null,
                            colors = profileBotanicalChipColors(),
                            leadingIcon = { ConnectionSignalMark(kind, null, BotanicalChrome.accent, Modifier.size(17.dp)) },
                            label = { Text(label) },
                            onClick = { save(saved, preferred = kind) },
                        )
                    }
                }
            }
            receipt?.let { saved ->
                Text("Incoming requests", color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                val supported = listOfNotNull(
                    saved.acceptsSpark?.let { "Spark" to it },
                    saved.acceptsFlare?.let { "Flare" to it },
                )
                if (supported.size < 2) {
                    Text("Some incoming request settings aren't available on this server.", color = BotanicalChrome.muted, fontSize = 12.sp)
                }
                if (supported.isNotEmpty()) {
                    Text("Turning a request type off affects new requests only.", color = BotanicalChrome.muted, fontSize = 12.sp)
                }
                supported.forEach { (kind, checked) ->
                    val signal = if (kind == "Spark") "spark" else "flare"
                    SettingsToggleRow(
                        glyph = if (signal == "spark") "LZap" else "LFlame",
                        title = "Allow $kind requests",
                        description = if (checked) "Confirmed: accepts new requests" else "Confirmed: blocks new requests",
                        checked = checked,
                        enabled = !busy && error == null,
                        connectionSignal = signal,
                        onCheckedChange = { enabled ->
                            if (signal == "spark") save(saved, spark = enabled) else save(saved, flare = enabled)
                        },
                    )
                }
            }
            receipt?.let { saved ->
                saved.connectionLimit?.let { limit ->
                    var input by remember(owner, epoch, saved.revision, limit) { mutableStateOf(limit.toString()) }
                    var reviewedLimit by remember(owner, epoch, saved.revision, limit, foregroundStamp) {
                        mutableStateOf<Pair<Int, Long?>?>(null)
                    }
                    val value = input.toIntOrNull()
                    Text("Connection limit", color = BotanicalChrome.text, fontWeight = FontWeight.SemiBold)
                    Text("Applies to future connections. Existing connections stay in place. Set 0 for no limit.",
                        color = BotanicalChrome.muted, fontSize = 12.sp)
                    saved.activeConnections?.let { count ->
                        Text(
                            if (limit > 0 && count >= limit.toLong()) {
                                "$count active · At or above your limit. New accepts are paused."
                            } else if (limit == 0) {
                                "$count active · No limit"
                            } else {
                                "$count of $limit used"
                            },
                            color = BotanicalChrome.muted,
                            fontSize = 12.sp,
                        )
                    }
                    androidx.compose.material3.OutlinedTextField(
                        value = input,
                        onValueChange = { if (it.length <= 10 && it.all { digit -> digit in '0'..'9' }) input = it },
                        enabled = !busy && error == null,
                        singleLine = true,
                        isError = value == null && input.isNotEmpty(),
                        label = { Text("Maximum connections") },
                        keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(
                            keyboardType = androidx.compose.ui.text.input.KeyboardType.Number
                        ),
                        modifier = Modifier.fillMaxWidth(),
                    )
                    if (input.isNotEmpty() && value == null) {
                        Text("Enter a smaller number.", color = SubPageInk.Rose400, fontSize = 12.sp)
                    }
                    androidx.compose.material3.TextButton(
                        enabled = !busy && error == null && value != null && value != limit,
                        onClick = {
                            val proposed = value ?: return@TextButton
                            val usage = saved.activeConnections
                            if (proposed > 0 && (usage == null || usage >= proposed.toLong())) {
                                reviewedLimit = proposed to usage
                            } else save(saved, limit = proposed)
                        },
                    ) { Text("Save limit", color = BotanicalChrome.accent) }
                    reviewedLimit?.let { (proposed, reviewedUsage) ->
                        val sameUsage = saved.activeConnections == reviewedUsage
                        androidx.compose.material3.AlertDialog(
                            onDismissRequest = { reviewedLimit = null },
                            title = { Text("Review connection limit") },
                            text = {
                                Text(when {
                                    !sameUsage -> "Connection usage changed. Close this review and check the new usage before saving."
                                    reviewedUsage == null -> "Current usage is unavailable. A limit of $proposed pauses new accepts if usage reaches it. Existing connections stay."
                                    else -> "You have $reviewedUsage active connections. A limit of $proposed pauses new accepts until usage is below it. Existing connections stay."
                                })
                            },
                            confirmButton = {
                                androidx.compose.material3.TextButton(enabled = sameUsage && !busy && error == null, onClick = {
                                    reviewedLimit = null
                                    if (receipt?.activeConnections == reviewedUsage) save(saved, limit = proposed)
                                }) { Text("Save limit") }
                            },
                            dismissButton = {
                                androidx.compose.material3.TextButton(onClick = { reviewedLimit = null }) { Text("Keep editing") }
                            },
                        )
                    }
                }
            }
            if (unavailable) Text("Connection preferences are unavailable on this server.", color = BotanicalChrome.muted, fontSize = 12.sp)
            error?.let {
                Text(it, color = SubPageInk.Rose400, fontSize = 12.sp)
                androidx.compose.material3.TextButton(enabled = !busy, onClick = { retry++ }) {
                    Text("Refresh preference", color = BotanicalChrome.accent)
                }
            }
        }
    }
}

// REALTIME

@Composable
private fun RealtimeSection(repository: PulseRepository, connected: Boolean, onlineCount: Int) {
    val context = LocalContext.current
    val deviceOnline = remember {
        runCatching {
            val cm = context.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            val caps = cm.getNetworkCapabilities(cm.activeNetwork)
            caps?.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) == true
        }.getOrDefault(false)
    }
    SettingsGroup("Connection") {
        SettingsStaticRow(
            glyph = if (connected) "LShieldCheck" else "LTriangleAlert",
            title = if (connected) "Realtime socket" else "Reconnecting",
            caption = if (connected) {
                "Connected - messages, presence and typing stream live."
            } else {
                "Socket offline - outgoing messages queue in the offline outbox."
            },
            trailing = { SettingsStatusBadge(if (connected) "ok" else "off", if (connected) "Live" else "Down") },
        )
        SettingsStaticRow(
            glyph = "LUsersRound",
            title = "People online now",
            caption = "Live presence snapshot from the socket server.",
            trailing = { SettingsStatusBadge("info", onlineCount.toString()) },
        )
        SettingsStaticRow(
            glyph = if (deviceOnline) "LWifi" else "LCloudOff",
            title = "Device network",
            caption = if (deviceOnline) {
                "This device is online - delivery is instant."
            } else {
                "This device is offline - messages wait in the queue."
            },
            trailing = { SettingsStatusBadge(if (deviceOnline) "ok" else "warn", if (deviceOnline) "Online" else "Offline") },
        )
    }
    SettingsGroup("Voice") {
        SettingsStaticRow(
            glyph = "LMic",
            title = "Voice rooms",
            caption = "Studio capture with echo cancellation, noise suppression and auto gain. Quality presets are not configurable yet.",
        )
    }
}

@Composable
private fun SettingsReadingPreview() {
    val stronger = app.pulse.ui.LocalPulseHighContrast.current
    val platformContrast = app.pulse.ui.LocalPulseSystemHighContrast.current
    val effectiveScale = androidx.compose.ui.platform.LocalDensity.current.fontScale
    val systemScale = LocalConfiguration.current.fontScale
    val sizeSource = if (effectiveScale > systemScale + 0.005f) "Anuxeve minimum text size" else "Android text size"
    val contrast = when {
        platformContrast -> "Android increased contrast"
        stronger -> "Anuxeve increased contrast"
        else -> "Standard contrast"
    }
    val shape = RoundedCornerShape(16.dp)
    Column(
        Modifier.fillMaxWidth().padding(8.dp).background(BotanicalChrome.panel, shape)
            .border(if(stronger) 1.5.dp else 1.dp, settingsOutline, shape).padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        Text("A moment to read", color = settingsTitleInk, style = androidx.compose.material3.MaterialTheme.typography.titleMedium,
            modifier = Modifier.semantics { heading() })
        Text("This sample uses your current text size and contrast. It isn’t a message.",
            color = settingsTitleInk, style = androidx.compose.material3.MaterialTheme.typography.bodyLarge)
        Text(sizeSource, color = settingsSecondaryInk, style = androidx.compose.material3.MaterialTheme.typography.labelLarge)
        Text(contrast, color = settingsSecondaryInk, style = androidx.compose.material3.MaterialTheme.typography.labelLarge)
    }
}

// ACCESSIBILITY

@Composable
private fun AccessibilitySection(
    textSizeFloor:String,textSizeSaveFailed:Boolean,onTextSize:(String)->Unit,
    raisedContrast:Boolean,contrastSaveFailed:Boolean,onContrast:(Boolean)->Unit,
    prefs: ResolvedPrefs,
    hapticsOn: Boolean,
    onPrefs: (WirePulsePrefs) -> Unit,
    onHaptics: (Boolean) -> Unit,
) {
    val sysReduced = app.pulse.ui.LocalPulseSystemReducedMotion.current
    val effectiveReduced = app.pulse.ui.LocalPulseReducedMotion.current
    val sensitivity by MagicGestureDeviceSettings.observe()
    val device=LocalContext.current
    val voiceLifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val voicePhase by voiceLifecycle.currentStateFlow.collectAsState()
    val voiceForeground = voicePhase == androidx.lifecycle.Lifecycle.State.RESUMED
    var voiceSettingsFailed by remember(device, voiceForeground) { mutableStateOf(false) }
    var voiceStatus by remember(device, voiceForeground) {
        mutableStateOf<VoiceAccessSettings.Status?>(null)
    }
    LaunchedEffect(device, voiceForeground) {
        if (voiceForeground) {
            val status = withContext(Dispatchers.IO) { VoiceAccessSettings.status(device) }
            if (voiceLifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED) voiceStatus = status
        }
    }
    SettingsGroup("Reading preview") {
        SettingsReadingPreview()
    }
    SettingsGroup("Voice controls") {
        SettingsStaticRow(
            glyph = "LAccessibility", title = "Android Voice Access",
            caption = "Android handles spoken commands when Voice Access is listening. Anuxeve does not listen for commands.",
        )
        if (voiceForeground) {
            val status = when (voiceStatus) {
                VoiceAccessSettings.Status.ENABLED ->
                    "Enabled in Android. To start listening, use the Voice Access button or notification if offered."
                VoiceAccessSettings.Status.AVAILABLE ->
                    "Available but off. In Android Accessibility settings, choose Voice Access and turn it on."
                VoiceAccessSettings.Status.NOT_LISTED ->
                    "Voice Access wasn’t listed by Android. Look in Accessibility settings; if it’s missing, get Voice Access by Google from Google Play."
                VoiceAccessSettings.Status.UNKNOWN ->
                    "Anuxeve couldn’t check Voice Access. You can check it in Android Accessibility settings."
                null -> "Checking Android’s Voice Access setting…"
            }
            Text(status, color = settingsSecondaryInk, fontSize = 12.sp,
                modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp)
                    .semantics { liveRegion = LiveRegionMode.Polite })
        }
        TextButton(enabled = voiceForeground, onClick = {
            if (voiceLifecycle.currentState == androidx.lifecycle.Lifecycle.State.RESUMED) {
                voiceSettingsFailed = !VoiceAccessSettings.open(device)
            }
        }) {
            Text("Open Android Accessibility settings")
        }
        if (voiceSettingsFailed) {
            Text("Couldn’t open Settings. On your device, open Settings, then Accessibility, then Voice Access.",
                color = settingsSecondaryInk, fontSize = 12.sp, modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp)
                    .semantics { liveRegion = LiveRegionMode.Polite })
        }
        SettingsStaticRow(
            glyph = "LMessageCircle", title = "Try in a chat",
            caption = "Say “Show labels” or “Show numbers”, then “Tap” and the label or number. Try “Tap Message”, then “Tap Send message” after composing.",
        )
        SettingsStaticRow(
            glyph = "LMessagesSquare", title = "Try in a thread",
            caption = "Try “Tap Reply”, then “Tap Send reply” after composing. If labels vary, say “Show numbers” and use the number Android displays.",
        )
    }
    SettingsGroup("Magic Gesture sensitivity"){
        SettingsPickerBlock(glyph="LAccessibility",title="Swipe and shake strength",
            caption="Only changes how much movement reveals a Magic message. Tap and microphone behavior are unchanged."){
            SettingsPillPicker(value=sensitivity.sensitivity.wire,options=listOf("light" to "Light","standard" to "Standard","firm" to "Firm"),
                glyphFor={"LAccessibility"},onChange={MagicGestureDeviceSettings.setSensitivity(device,MagicGestureSensitivity.from(it))})
        }
        app.pulse.ui.media.MagicGestureSwipePractice(Modifier.padding(horizontal = 12.dp, vertical = 8.dp))
    }
    SettingsGroup("Contrast"){
        val systemContrast=app.pulse.ui.LocalPulseSystemHighContrast.current
        SettingsToggleRow(glyph="LAccessibility",title="Increase contrast",
            description=if(systemContrast)"Android increased contrast is active. The app cannot lower it."
                else "Stronger text, boundaries, and solid backgrounds on supported surfaces.",
            checked=raisedContrast||systemContrast,enabled=!systemContrast,onCheckedChange=onContrast)
        if(contrastSaveFailed)Text("Couldn't save the contrast setting.",color=SubPageInk.Rose400,fontSize=12.sp)
    }
    SettingsGroup("Text size"){
        SettingsPickerBlock(glyph="LAccessibility",title="Minimum text size",
            caption="This device only. Larger Android system text still takes priority."){
            SettingsPillPicker(value=textSizeFloor,options=listOf("system" to "System","larger" to "Larger","largest" to "Largest"),
                glyphFor={"LAccessibility"},onChange=onTextSize)
        }
        if(textSizeSaveFailed)Text("Couldn't save text size.",color=SubPageInk.Rose400,fontSize=12.sp)
    }
    SettingsGroup("Motion") {
        SettingsToggleRow(
            glyph = "LAccessibility",
            title = "Reduced motion",
            description = "Reduce decorative movement and show message effects without animation.",
            checked = prefs.reducedMotion,
            onCheckedChange = { onPrefs(WirePulsePrefs(reducedMotion = it)) },
        )
        SettingsStaticRow(
            glyph = "LMonitor",
            title = "System preference",
            caption = if (sysReduced) "Android has removed animations. This overrides the app switch."
                else "Android has not turned off animations.",
            trailing = { SettingsStatusBadge("info", if (sysReduced) "Reduced" else "Default") },
        )
    }
    SettingsFooterNote(if (effectiveReduced) "Reduced motion is active." else "Decorative motion is allowed.")
    SettingsGroup("Touch feedback") {
        SettingsToggleRow(
            glyph = "LVibrate",
            title = "Haptics",
            description = "Vibration on taps, sends and incoming alerts - where the device supports it.",
            checked = hapticsOn,
            onCheckedChange = onHaptics,
        )
    }
}

// DATA & STORAGE

/** Scale marks describe configured dimensions, not the size of a particular file. */
@Composable
private fun PhotoEncodingRuler(edge: Int, reference: Int, ink: Color) {
    androidx.compose.foundation.Canvas(Modifier.fillMaxWidth().height(20.dp)) {
        if (reference <= 0 || size.width <= 10.dp.toPx()) return@Canvas
        val inset = 5.dp.toPx()
        val width = size.width - 2 * inset
        val y = size.height * .40f
        fun point(fraction: Float, dy: Float = 0f) =
            androidx.compose.ui.geometry.Offset(inset + width * fraction, y + dy.dp.toPx())
        drawLine(ink.copy(alpha = .32f), point(0f), point(1f), .85.dp.toPx())
        for (tick in 0..4) {
            val mark = tick / 4f
            drawLine(ink.copy(alpha = .52f), point(mark, 3f), point(mark, 6f), .8.dp.toPx())
        }
        val active = (edge.toFloat() / reference).coerceIn(0f, 1f)
        drawLine(ink.copy(alpha = .87f), point(0f), point(active), 1.5.dp.toPx(),
            androidx.compose.ui.graphics.StrokeCap.Round)
        val center = point(active)
        val r = 3.dp.toPx()
        val facet = androidx.compose.ui.graphics.Path().apply {
            moveTo(center.x, center.y - r)
            lineTo(center.x + r, center.y)
            lineTo(center.x, center.y + r)
            lineTo(center.x - r, center.y)
            close()
        }
        drawPath(facet, ink)
    }
}

@Composable
private fun DataSection(
    photoDownload:String,photoDownloadSaveFailed:Boolean,onPhotoDownload:(String)->Unit,
    photoQuality:String,photoQualityFailed:Boolean,onPhotoQuality:(String)->Unit,
    readBackup: suspend () -> app.pulse.domain.settings.DevicePreferenceBackup,
    restoreBackup: suspend (String, app.pulse.domain.settings.DevicePreferenceBackup, app.pulse.domain.settings.DevicePreferenceBackup) -> Boolean,
    repository: PulseRepository,
    viewerId: String,
    localRecovery: @Composable () -> Unit,
    onOpenHub: () -> Unit,
) {
    SettingsGroup("Backup") {
        Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
            androidx.compose.runtime.key(viewerId, repository.attachmentSessionKey()) {
                app.pulse.feature.settings.DeviceBackupOptions(viewerId, readBackup, restoreBackup)
            }
        }
    }
    SettingsGroup("Cache management") {
        Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
            app.pulse.feature.settings.CacheManagementControls()
        }
    }
    SettingsGroup("Media quality"){
        SettingsPickerBlock(glyph="LImage",title="Photos you send",
            caption="Controls how ordinary photos are prepared before sending. GIFs and other files are unchanged."){
            SettingsPillPicker(value=photoQuality,options=listOf("saver" to "Data saver","balanced" to "Balanced","detail" to "More detail"),
                glyphFor={"LImage"},onChange=onPhotoQuality)
        }
        val currentQuality = app.pulse.ui.media.ChatPhotoQuality.from(photoQuality)
        Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
            Text("Longest edge: up to ${currentQuality.maxEdge} px", color = BotanicalChrome.text,
                style = MaterialTheme.typography.bodySmall)
            Text("JPEG quality setting: ${currentQuality.jpeg}%", color = settingsSecondaryInk,
                style = MaterialTheme.typography.labelSmall)
            PhotoEncodingRuler(currentQuality.maxEdge,
                app.pulse.ui.media.ChatPhotoQuality.entries.maxOf { it.maxEdge }, BotanicalChrome.accent)
            androidx.compose.runtime.key(viewerId, repository.attachmentSessionKey()) {
                app.pulse.feature.settings.SettingsPhotoQualityComparison(viewerId, photoQuality)
            }
        }
        if(photoQualityFailed)Text("Couldn't save photo quality.",color=SubPageInk.Rose400,fontSize=12.sp)
    }
    SettingsGroup("Automatic downloads"){
        SettingsPickerBlock(glyph="LImage",title="Chat photos",
            caption="Controls full-size chat photos on this device. With Unmetered, loading on another network requires an explicit tap. GIFs, files, and view-once media always need a tap."){
            SettingsPillPicker(value=photoDownload,options=listOf("any" to "Any network","unmetered" to "Unmetered","manual" to "Manually"),
                glyphFor={"LImage"},onChange=onPhotoDownload)
        }
        val eligible = app.pulse.ui.media.LocalChatUnmetered.current.eligible
        val now = when (photoDownload) {
            "any" -> "Eligible photos can load without a tap on any connection."
            "unmetered" -> if (eligible) "Unmetered connection detected. Eligible photos can load automatically."
                else "No unmetered connection confirmed. Tap to load an individual photo."
            else -> "Automatic loading is off. Tap an individual photo to load it."
        }
        Text(now, color = settingsSecondaryInk, style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp))
        if(photoDownloadSaveFailed)Text("Couldn't save the photo download setting.",color=SubPageInk.Rose400,fontSize=12.sp)
    }
    var stats by remember(repository, viewerId) { mutableStateOf<UserStats?>(null) }
    var loading by remember(repository, viewerId) { mutableStateOf(true) }
    var failed by remember(repository, viewerId) { mutableStateOf(false) }

    val actionRepository = remember(repository, viewerId) { repository.boundToCurrentAccount() }
    val actionScope = androidx.compose.runtime.rememberCoroutineScope()
    suspend fun loadStats() {
        loading = true
        failed = false
        try {
            val result = actionRepository.userStats(viewerId).getOrThrow()
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            stats = result
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            failed = true
        } finally {
            loading = false
        }
    }
    LaunchedEffect(actionRepository, viewerId) {
        if (viewerId.isNotBlank()) loadStats()
        else loading = false
    }

    Column(
        Modifier
            .fillMaxWidth()
            .padding(bottom = 18.dp),
    ) {
        Text(
            "YOUR FOOTPRINT",
            color = settingsSecondaryInk,
            fontSize = 10.5.sp,
            fontWeight = FontWeight.Bold,
            letterSpacing = 1.4.sp,
            modifier = Modifier.padding(start = 6.dp, bottom = 6.dp),
        )
        Column(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(24.dp))
                .background(BotanicalChrome.control(SubPageInk.Panel, 0xD9211824, 0xD9172425))
                .border(1.dp, BotanicalChrome.border, RoundedCornerShape(24.dp))
                .padding(12.dp),
        ) {
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(bottom = 10.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                SettingsIconTile("LDatabase")
                Column(Modifier.weight(1f)) {
                    Text("Live counts", color = SubPageInk.Zinc50, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                    Text("Straight from the Pulse database.", color = settingsSecondaryInk, fontSize = 12.sp)
                }
                Box(
                    Modifier
                        .size(48.dp)
                        .clip(CircleShape)
                        .background(BotanicalChrome.field)
                        .clickable(enabled = !loading && viewerId.isNotBlank(), role = Role.Button) {
                            if (!loading) actionScope.launch { loadStats() }
                        },
                    contentAlignment = Alignment.Center,
                ) {
                    if (loading) {
                        CircularProgressIndicator(Modifier.size(16.dp), color = BotanicalChrome.accent, strokeWidth = 2.dp)
                    } else {
                        MirrorLucideIcon("LRefreshCw", tint = BotanicalChrome.accent,
                            modifier = Modifier.size(16.dp), description = "Refresh footprint")
                    }
                }
            }
            when {
                viewerId.isBlank() -> {
                    Text(
                        "Sign in to see your stats.",
                        color = SubPageInk.Zinc400,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Medium,
                        modifier = Modifier.padding(bottom = 4.dp),
                    )
                }
                loading -> {
                    Text(
                        "Loading your footprint...",
                        color = settingsSecondaryInk,
                        fontSize = 13.sp,
                        modifier = Modifier.padding(bottom = 4.dp),
                    )
                }
                stats == null -> {
                    Text(
                        "Couldn't load your stats.",
                        color = SubPageInk.Zinc400,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.Medium,
                        modifier = Modifier.padding(bottom = 4.dp),
                    )
                }
                else -> {
                    val s = stats!!
                    if (failed) {
                        Text("Couldn’t refresh your stats. Showing the last loaded counts.",
                            color = settingsSecondaryInk, fontSize = 12.sp,
                            modifier = Modifier.padding(bottom = 8.dp))
                    }
                    Row(
                        Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        SettingsStatTile("LMessagesSquare", s.messages, "Messages sent", Modifier.weight(1f))
                        SettingsStatTile("LImage", s.photos, "Photos", Modifier.weight(1f))
                        SettingsStatTile("LMic", s.voiceNotes, "Voice notes", Modifier.weight(1f))
                    }
                    Spacer(Modifier.height(8.dp))
                    Row(
                        Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        SettingsStatTile("LUserRound", s.chats, "Chats", Modifier.weight(1f))
                        SettingsStatTile("LUsersRound", s.groups, "Groups", Modifier.weight(1f))
                        SettingsStatTile("LCalendarDays", s.days, "Days since joining", Modifier.weight(1f))
                    }
                }
            }
        }
    }

    localRecovery()

    SettingsGroup("Install") {
        SettingsStaticRow(
            glyph = "LSmartphone",
            title = "Install Pulse",
            caption = "This is the native app - it is already installed on your device.",
        )
    }

    SettingsGroup("Explore") {
        SettingsPickerRow(
            glyph = "LInfo",
            title = "The Hub",
            caption = "Wallet · Tasks · Market · Swap · Apps · Logs",
            value = "Open",
            onClick = onOpenHub,
        )
    }
}

@Composable
private fun SettingsStatTile(glyph: String, value: Long, label: String, modifier: Modifier = Modifier) {
    Column(
        modifier
            .clip(RoundedCornerShape(16.dp))
            .background(BotanicalChrome.field)
            .border(1.dp, BotanicalChrome.border, RoundedCornerShape(16.dp))
            .padding(10.dp),
    ) {
        MirrorLucideIcon(glyph, tint = BotanicalChrome.accent, modifier = Modifier.size(16.dp))
        Spacer(Modifier.height(6.dp))
        Text(
            value.toString(),
            color = BotanicalChrome.text,
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold,
            maxLines = 1,
        )
        Text(label, color = BotanicalChrome.control(MirrorArt.TextSoft, 0xFFD2BCCF, 0xFFBBCDC7), fontSize = 10.5.sp, lineHeight = 13.sp)
    }
}

// ABOUT

@Composable
private fun AboutSection() {
    val context = LocalContext.current
    Column(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(SubPageInk.Panel)
            .border(1.dp, SubPageInk.PanelBorder, RoundedCornerShape(24.dp))
            .padding(16.dp)
            .padding(bottom = 18.dp),
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Box(
                Modifier
                    .size(44.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(Brush.linearGradient(listOf(Color(0xFFFBBF24), Color(0xFFEA580C)))),
                contentAlignment = Alignment.Center,
            ) {
                MirrorLucideIcon("LSparkles", tint = Color.White, modifier = Modifier.size(20.dp))
            }
            Column(Modifier.weight(1f)) {
                Text("Pulse", color = SubPageInk.Zinc50, fontSize = 15.sp, fontWeight = FontWeight.Bold)
                Text("Real-time chat with a built-in economy", color = settingsSecondaryInk, fontSize = 12.sp)
            }
            SettingsStatusBadge("info", "v$SETTINGS_VERSION")
        }
        Text(
            "Features can depend on your account and gateway. For help with this version, open Settings → Support.",
            color = settingsSecondaryInk,
            fontSize = 12.5.sp,
            lineHeight = 18.sp,
            modifier = Modifier.padding(top = 12.dp),
        )
    }

    app.pulse.android.AnuxeveLegalLinks(app.pulse.core.PulseEndpoints.gatewayHttpUrl)

    SettingsGroup("Build") {
        SettingsStaticRow(
            glyph = "LInfo",
            title = "Version",
            caption = SETTINGS_VERSION,
            trailing = { SettingsStatusBadge("info", "Stable") },
        )
        SettingsStaticRow(
            glyph = "LComponent",
            title = "Framework",
            caption = "Kotlin · Jetpack Compose · Material 3",
        )
        SettingsStaticRow(
            glyph = "LCommand",
            title = "Realtime",
            caption = "socket.io relay on port 3003 via the gateway",
        )
        SettingsStaticRow(
            glyph = "LDatabase",
            title = "Data",
            caption = "Prisma ORM + SQLite on the server, zero mock data",
        )
    }

    SettingsGroup("Project") {
        Row(
            Modifier
                .fillMaxWidth()
                .clickable {
                    runCatching {
                        context.startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(GITHUB_URL)))
                    }
                }
                .padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            SettingsIconTile("LGithub")
            Column(Modifier.weight(1f)) {
                Text("GitHub repository", color = SubPageInk.Zinc50, fontSize = 14.sp, fontWeight = FontWeight.SemiBold)
                Text(
                    "GrapseeAgency/the-mystrious-chat-app",
                    color = settingsSecondaryInk,
                    fontSize = 12.sp,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
            MirrorLucideIcon("LExternalLink", tint = SubPageInk.Zinc600, modifier = Modifier.size(16.dp))
        }
    }

    Column(
        Modifier
            .fillMaxWidth()
            .padding(top = 4.dp, bottom = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        MirrorLucideIcon("LHeart", tint = SubPageInk.Amber500, modifier = Modifier.size(16.dp))
        Spacer(Modifier.height(6.dp))
        Text("Made with Pulse", color = SubPageInk.Zinc300, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
        Text(
            "Version $SETTINGS_VERSION · chats, hub economy and settings sync live",
            color = settingsSecondaryInk,
            fontSize = 11.sp,
        )
    }
}

@Composable
private fun MirrorLocalRecovery(
    repository: PulseRepository,
    owner: String,
    drafts: Map<String, String>?,
    outbox: List<app.pulse.domain.model.OutboxEntry>?,
    onDiscard: (app.pulse.domain.model.OutboxEntry) -> Unit,
    onRetry: (app.pulse.domain.model.OutboxEntry) -> Unit,
    busy: Set<String>,
    recoveryNotice: String?,
) {
    val epoch = repository.attachmentSessionKey()
    val target = remember(repository, owner, epoch) { repository.boundToCurrentAccount() }
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val context = androidx.compose.ui.platform.LocalContext.current
    val conversationFlow = remember(target, owner, epoch) { target.observeConversations() }
    val conversations by conversationFlow.collectAsState(initial = emptyList())
    val titles = conversations.associate { it.id to it.title }
    var foreground by remember(target, owner, epoch, lifecycle) { mutableStateOf(Any()) }
    var draftReview by remember(target, owner, epoch) {
        mutableStateOf<Pair<app.pulse.domain.model.ComposerDraftToken, String>?>(null)
    }
    var queueReview by remember(target, owner, epoch) { mutableStateOf<app.pulse.domain.model.OutboxEntry?>(null) }
    var workingDraft by remember(target, owner, epoch) { mutableStateOf(false) }
    var draftNotice by remember(target, owner, epoch) { mutableStateOf<String?>(null) }

    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && target.viewerId == owner &&
        lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    DisposableEffect(target, owner, epoch, lifecycle) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foreground = Any(); draftReview = null; queueReview = null; draftNotice = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose {
            lifecycle.removeObserver(observer)
            foreground = Any(); draftReview = null; queueReview = null
        }
    }
    fun prepareDraft(key: String, displayed: String) {
        if (!current() || workingDraft) return
        val stamp = foreground
        workingDraft = true; draftNotice = null
        scope.launch {
            try {
                val token = target.captureDraftReview(key, displayed)
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (!current() || foreground !== stamp) return@launch
                if (token == null) draftNotice = "This draft changed. Review the current text before discarding."
                else draftReview = token to displayed
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (current() && foreground === stamp) draftNotice = "Couldn’t prepare the draft for review."
            } finally { workingDraft = false }
        }
    }

    if (!current() || phase != androidx.lifecycle.Lifecycle.State.RESUMED) return
    SettingsGroup("Drafts & outbox") {
        draftNotice?.let { Text(it, fontSize = 12.sp, color = BotanicalChrome.muted) }
        recoveryNotice?.let { Text(it, fontSize = 12.sp, color = BotanicalChrome.muted) }
        SettingsStaticRow(glyph = "LFileText", title = "Saved drafts", caption = "Review drafts individually before discarding.",
            trailing = { SettingsStatusBadge("info", drafts?.size?.toString() ?: "…") })
        drafts.orEmpty().entries.sortedBy { it.key }.forEach { (key, text) ->
            val location = runCatching { app.pulse.domain.model.composerDraftScope(key) }.getOrNull()
            if (location != null) {
                val title = titles[location.first]?.takeIf { it.isNotBlank() } ?: "Conversation"
                Column(Modifier.fillMaxWidth().padding(vertical = 4.dp).clip(RoundedCornerShape(12.dp))
                    .background(BotanicalChrome.field).padding(10.dp)) {
                    Text(if (location.second == null) title else "$title · Thread draft", color = BotanicalChrome.accent, fontSize = 13.sp)
                    Text(text, color = BotanicalChrome.text, fontSize = 13.sp, maxLines = 3)
                    androidx.compose.material3.TextButton(onClick = {
                        if (current()) app.pulse.ui.text.SensitiveClipboard.copy(context, "composer-draft", text)
                    }) { Text("Copy text") }
                    androidx.compose.material3.TextButton(onClick = { prepareDraft(key, text) }, enabled = !workingDraft) {
                        Text("Review discard")
                    }
                }
            }
        }
        if (drafts == null) Text("Checking drafts…", fontSize = 12.sp, color = BotanicalChrome.muted)
        else if (drafts.isEmpty()) Text("No composer drafts.", fontSize = 12.sp, color = BotanicalChrome.muted)
        SettingsStaticRow(glyph = "LCloudOff", title = "Offline queue", caption = "Review or retry each saved send.",
            trailing = { SettingsStatusBadge("info", outbox?.size?.toString() ?: "…") })
        outbox.orEmpty().forEach { row ->
            Column(Modifier.fillMaxWidth().padding(vertical = 4.dp).clip(RoundedCornerShape(12.dp))
                .background(BotanicalChrome.field).padding(10.dp)) {
                Text(if (row.failureReason == null) "Waiting to send" else "Not sent: kept for recovery",
                    fontSize = 13.sp, color = if (row.failureReason == null) BotanicalChrome.accent else SubPageInk.Rose400)
                Text(row.content, color = BotanicalChrome.text, fontSize = 13.sp, maxLines = 4)
                row.failureReason?.let { Text(it, color = SubPageInk.Rose400, fontSize = 11.sp) }
                androidx.compose.material3.TextButton(onClick = {
                    if (current()) app.pulse.ui.text.SensitiveClipboard.copy(context, "outbox-content", row.content)
                }) { Text("Copy text") }
                Row {
                    if (row.failureReason != null) {
                        androidx.compose.material3.TextButton(enabled = row.clientId !in busy, onClick = {
                            if (current() && row in outbox.orEmpty()) onRetry(row)
                        }) { Text("Retry original") }
                    }
                    androidx.compose.material3.TextButton(enabled = row.clientId !in busy, onClick = {
                        if (current() && row in outbox.orEmpty()) queueReview = row
                    }) { Text("Review discard") }
                }
            }
        }
        if (outbox == null) Text("Checking outgoing messages…", fontSize = 12.sp, color = BotanicalChrome.muted)
        else if (outbox.isEmpty()) Text("No retained outgoing messages.", fontSize = 12.sp, color = BotanicalChrome.muted)
    }
    draftReview?.let { review ->
        val (token, text) = review
        androidx.compose.material3.AlertDialog(onDismissRequest = { draftReview = null },
            title = { Text("Discard this draft?") },
            text = { Text(text, modifier = Modifier.heightIn(max = 220.dp).verticalScroll(rememberScrollState())) },
            confirmButton = { androidx.compose.material3.TextButton(onClick = {
                val confirmed = draftReview == review
                draftReview = null
                if (!confirmed || !current() || workingDraft) return@TextButton
                if (drafts?.get(token.storageKey) != text) {
                    draftNotice = "This draft changed. Review the current text before discarding."
                    return@TextButton
                }
                val stamp = foreground
                workingDraft = true
                scope.launch {
                    try {
                        val removed = target.clearDraftIfUnchanged(token, text)
                        if (current() && foreground === stamp) draftNotice = if (removed) "Draft discarded."
                            else "This draft changed. Review the current text before discarding."
                    } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
                    catch (_: Exception) {
                        if (current() && foreground === stamp) draftNotice = "Draft discard was not confirmed."
                    } finally { workingDraft = false }
                }
            }) { Text("Discard draft") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { draftReview = null }) { Text("Keep") } })
    }
    queueReview?.let { reviewed ->
        androidx.compose.material3.AlertDialog(onDismissRequest = { queueReview = null },
            title = { Text("Discard this recovery copy?") },
            text = { Text("Only this saved send is affected. A send already in flight may still arrive.") },
            confirmButton = { androidx.compose.material3.TextButton(onClick = {
                val confirmed = queueReview == reviewed
                queueReview = null
                if (confirmed && current() && reviewed.clientId !in busy && reviewed in outbox.orEmpty()) onDiscard(reviewed)
            }, enabled = reviewed in outbox.orEmpty() && reviewed.clientId !in busy) { Text("Discard recovery copy") } },
            dismissButton = { androidx.compose.material3.TextButton(onClick = { queueReview = null }) { Text("Keep") } })
    }
}

@Composable
private fun MirrorComposerRecovery(repository: PulseRepository, owner: String) {
    val epoch = repository.attachmentSessionKey()
    val target = remember(repository,owner,epoch) { repository.boundToCurrentAccount() }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val lifecycle = androidx.lifecycle.compose.LocalLifecycleOwner.current.lifecycle
    val phase by lifecycle.currentStateFlow.collectAsState()
    var foreground by remember(owner, epoch, lifecycle) { mutableStateOf(Any()) }
    var reloadNeeded by remember(owner, epoch) { mutableStateOf(true) }
    var measured by remember(owner, epoch) { mutableStateOf(false) }
    fun current() = epoch != null && repository.attachmentSessionKey() == epoch && target.viewerId == owner &&
        lifecycle.currentState.isAtLeast(androidx.lifecycle.Lifecycle.State.RESUMED)
    // R46 section-5 re-audit: recovered composer text is message content
    // leaving message storage - the copy rides the sensitive clip flag too.
    val copyContext = androidx.compose.ui.platform.LocalContext.current
    var rows by remember(owner,epoch) { mutableStateOf<List<app.pulse.domain.model.ComposerRecoveryEntry>>(emptyList()) }
    var cursor by remember(owner,epoch) { mutableStateOf<String?>(null) }
    var busy by remember(owner,epoch) { mutableStateOf(false) }
    var notice by remember(owner,epoch) { mutableStateOf<String?>(null) }
    var armed by remember(owner,epoch) { mutableStateOf<Pair<app.pulse.domain.model.ComposerRecoveryEntry,String>?>(null) }
    DisposableEffect(lifecycle, target, epoch) {
        val observer = androidx.lifecycle.LifecycleEventObserver { _, event ->
            if (event == androidx.lifecycle.Lifecycle.Event.ON_PAUSE) {
                foreground = Any(); armed = null; rows = emptyList(); cursor = null
                measured = false; reloadNeeded = true; notice = null
            }
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer); foreground = Any(); armed = null }
    }
    fun load(more: Boolean = false) {
        if (busy || !current()) return
        val cursorToLoad = if (more) cursor ?: return else null
        val stamp = foreground
        armed = null; busy = true
        scope.launch {
            try {
                val page = target.composerRecoveryPage(cursorToLoad).getOrThrow()
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                if (current() && foreground === stamp && (!more || cursor == cursorToLoad)) {
                    rows = ((if (more) rows else emptyList()) + page.items).associateBy { it.key }.values.toList()
                    cursor = page.nextCursor
                    measured = true
                }
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (_: Exception) {
                if (current() && foreground === stamp) {
                    measured = false; rows = emptyList(); cursor = null
                    notice = "Could not load recovery. Your original text has not been discarded."
                }
            }
            finally { busy = false }
        }
    }
    fun act(row: app.pulse.domain.model.ComposerRecoveryEntry, action: String) {
        if (busy || !current() || !measured || rows.none { it.key == row.key && it.version == row.version }) return
        if (action != "retry" && armed != (row to action)) { armed = row to action; return }
        val stamp = foreground
        armed = null; busy = true
        scope.launch {
            try {
                target.recoverComposer(row,action).getOrThrow()
                if (current() && foreground === stamp) notice = if (action == "remove") "Local copy removed; server actions were not undone." else "Original text retained while the request is reconciled."
            } catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
            catch (error: Exception) {
                if (current() && foreground === stamp) notice = error.message ?: "Recovery changed. Refresh before trying again."
            } finally {
                if (current() && foreground === stamp) {
                    measured = false; rows = emptyList(); cursor = null; reloadNeeded = true
                }
                busy = false
            }
        }
    }
    LaunchedEffect(owner, epoch, phase, busy, reloadNeeded) {
        if (reloadNeeded && !busy && current()) { reloadNeeded = false; load() }
    }
    LaunchedEffect(armed) {
        if (armed != null) { delay(10_000); armed = null }
    }
    if (!current() || phase != androidx.lifecycle.Lifecycle.State.RESUMED) return
    SettingsGroup("Composer recovery") {
        androidx.compose.material3.TextButton(enabled=!busy,onClick={ load() }) { Text("Refresh recovery") }
        notice?.let { Text(it,fontSize=12.sp,color=SubPageInk.Zinc500) }
        if (measured && rows.isEmpty()) Text("No composer recovery copies.", fontSize = 12.sp, color = BotanicalChrome.muted)
        armed?.let { (_,action) -> Text(if (action == "replace") "Confirm to replace the server draft/edit with this saved version. A further server change still causes a conflict."
            else "Removing a local copy does NOT cancel a scheduled message or undo a send/edit already accepted by the server.",fontSize=12.sp,color=SubPageInk.Amber400) }
        rows.forEach { row ->
            Column(Modifier.fillMaxWidth().padding(vertical=8.dp)) {
                Text(row.kind,fontSize=13.sp,color=SubPageInk.Amber400)
                if (row.text.isNotEmpty()) Text(row.text,fontSize=12.sp,maxLines=3)
                Text(row.notice,fontSize=11.sp,color=SubPageInk.Zinc500)
                if (row.text.isNotEmpty()) androidx.compose.material3.TextButton(onClick={ if (current()) app.pulse.ui.text.SensitiveClipboard.copy(copyContext, "composer-recovery", row.text) }) { Text("Copy text") }
                if (row.canRetry) androidx.compose.material3.TextButton(enabled=!busy,onClick={ act(row,"retry") }) { Text("Retry original") }
                if (row.canReplace) androidx.compose.material3.TextButton(enabled=!busy,onClick={ act(row,"replace") }) { Text(if (armed == (row to "replace")) "Confirm replacement" else "Use this version") }
                androidx.compose.material3.TextButton(enabled=!busy,onClick={ act(row,"remove") }) { Text(if (armed == (row to "remove")) "Confirm removal" else "Remove local copy") }
            }
        }
        if (cursor != null) androidx.compose.material3.TextButton(enabled=!busy,onClick={ load(true) }) { Text("Load more recovery") }
    }
}
