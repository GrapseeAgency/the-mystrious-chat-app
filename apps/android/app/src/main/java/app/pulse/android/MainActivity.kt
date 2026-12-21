package app.pulse.android

import app.pulse.ui.pulseAuthoredChromeDp
import app.pulse.ui.pulseAuthoredChromeSp
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.ui.text.style.TextOverflow
import android.app.Activity
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.compose.animation.EnterTransition
import androidx.compose.animation.ExitTransition
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.snap
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Icon
import androidx.compose.material3.Snackbar
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import androidx.core.view.WindowCompat
import androidx.fragment.app.FragmentActivity
import app.pulse.android.ui.AmbientField
import app.pulse.android.ui.FxMode
import app.pulse.android.ui.ParticleBurstHost
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.PulseNavStyle
import app.pulse.feature.calls.CallOverlay
import app.pulse.feature.calls.CallViewModel
import app.pulse.feature.calls.GroupCallBanner
import app.pulse.feature.calls.GroupCallOverlay
import app.pulse.feature.calls.GroupCallViewModel
import app.pulse.feature.calls.CallsView
import app.pulse.feature.calls.ContactsScreen
import app.pulse.feature.chat.ArchivedScreen
import app.pulse.feature.chat.ChatsScreen
import app.pulse.feature.chat.ChatRoomScreen
import app.pulse.feature.chat.ChannelsScreen
import app.pulse.feature.chat.GroupInfoScreen
import app.pulse.feature.chat.JoinInviteSheet
import app.pulse.feature.chat.MentionsScreen
import app.pulse.feature.chat.NewChatSheet
import app.pulse.feature.chat.PipOverlayViewModel
import app.pulse.feature.chat.PipPaneOverlay
import app.pulse.feature.chat.SavedLibraryScreen
import app.pulse.feature.chat.ThreadScreen
import app.pulse.feature.hub.HubScreen
import app.pulse.feature.calls.AddContactScreen
import app.pulse.feature.calls.UserPageScreen
import app.pulse.feature.settings.AboutSection
import app.pulse.feature.settings.AccessibilitySection
import app.pulse.feature.settings.AccountSection
import app.pulse.feature.settings.AppearanceSection
import app.pulse.feature.settings.BlockedListScreen
import app.pulse.feature.settings.ChatSection
import app.pulse.feature.settings.DataSection
import app.pulse.feature.settings.NotificationsSection
import app.pulse.feature.settings.PrivacySection
import app.pulse.feature.settings.RealtimeSection
import app.pulse.feature.settings.SettingsRootScreen
import app.pulse.feature.settings.ProfileEditScreen
import app.pulse.feature.settings.ProfileScreen
import app.pulse.feature.stories.StoriesViewModel
import app.pulse.feature.stories.StoryComposerScreen
import app.pulse.feature.stories.StoryViewerScreen
import app.pulse.feature.voice.ui.VoiceRoomsOverlay
import app.pulse.feature.voice.vm.VoiceRoomsViewModel
import app.pulse.ui.EmberPalette
import app.pulse.ui.PulseIcons
import app.pulse.ui.PulseMotion
import app.pulse.ui.PulsePalette
import app.pulse.ui.PulseTheme
import app.pulse.ui.emberBackdrop
import app.pulse.ui.pulseTabBackdrop
import app.pulse.ui.isPulseDarkTheme
import app.pulse.ui.pulseUiThemePageBackground
import app.pulse.ui.pulseGlass
import androidx.hilt.navigation.compose.hiltViewModel
import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.repeatOnLifecycle
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.delay
import dagger.hilt.android.AndroidEntryPoint
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

// EMB-A: the dock signal pair is now the ember gradient (amber -> deep);
// the names keep their historical slot so every nav style inherits the swap.
private val DockEmerald600 = Color(0xFFFFB86B)
private val DockTeal600 = Color(0xFFFF7A3D)
// EMB-A: inactive chrome is white 45% on the warm backdrop.
private val DockInactiveDark = Color.White.copy(alpha = 0.45f)
private val DockInactiveLight = Color(0xFF71717A)

/** Canonical tab order - drives dock layout + direction-aware transitions.
 *  Reference dock: Chats / Call / Updates / Profile. Contacts left the pill
 *  but stays a registered route reachable from the chats header menu. */
private val TAB_ROUTES = listOf("chats", "calls", "hub", "profile")

private data class DockTab(
    val route: String,
    val label: String,
    val activeIcon: ImageVector,
    val inactiveIcon: ImageVector,
    val carriesUnread: Boolean = false,
)

/** Registry parity with web NAV_ITEMS (nav-router.ts) - EMB-A PulseIcons voice.
 *  The dock speaks the reference labels: Chats / Call / Updates / Profile. */
private val DOCK_TABS = listOf(
    DockTab("chats", "Chats", PulseIcons.ChatBubble, PulseIcons.ChatBubble, carriesUnread = true),
    DockTab("calls", "Call", PulseIcons.Phone, PulseIcons.Phone),
    DockTab("hub", "Updates", PulseIcons.Refresh, PulseIcons.Refresh),
    DockTab("profile", "Profile", PulseIcons.Person, PulseIcons.Person),
)

/**
 * R10-a - launcher-shortcut request. [tab] is a validated TAB_ROUTES entry;
 * [action] is one of the SHORTCUT_ACTION_* ids (or null for plain tab jumps).
 */
data class ShortcutRequest(val tab: String? = null, val action: String? = null)

data class ExternalLinkRequest(
    val link: app.pulse.core.link.PulseDeepLink,
    val recipient: String?,
    val origin: String?,
    val nativeAlert:app.pulse.domain.model.NativeCallAlert?=null,
    val ticket: String = java.util.UUID.randomUUID().toString(),
    val messageNotification: Boolean = false,
    val groupedNotificationGateway: String? = null,
)

/** R10-a - extras + actions shared with res/xml/shortcuts.xml. */
const val ACTION_SHORTCUT = "app.pulse.android.action.SHORTCUT"
const val EXTRA_SHORTCUT_TAB = "pulse.shortcut.tab"
const val EXTRA_SHORTCUT_ACTION = "pulse.shortcut.action"
const val SHORTCUT_ACTION_NEW_MESSAGE = "new_message"
const val SHORTCUT_ACTION_SEARCH = "search"

/** Dock-scoped state - live unread total for the Chats badge (web useUnread). */
@HiltViewModel
class ShellViewModel @Inject constructor(
    repo: PulseRepository,
) : ViewModel() {
    val unread: StateFlow<Int> = repo.observeConversations()
        .map { list -> list.filter { !it.isArchived && !it.isSelf }.sumOf { it.badgeUnreadCount } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), 0)

    private val _searchTick = MutableStateFlow(0)
    val searchTick: StateFlow<Int> = _searchTick.asStateFlow()

    fun requestSearch() {
        _searchTick.value += 1
    }

    // Wave 6 - a pulse://invite code lands here and the chats surface raises
    // the JoinInviteSheet (web ?join= parity).
    private val _pendingInvite = MutableStateFlow<String?>(null)
    val pendingInvite: StateFlow<String?> = _pendingInvite.asStateFlow()

    fun postInvite(code: String) {
        _pendingInvite.value = code
    }

    fun consumeInvite() {
        _pendingInvite.value = null
    }
}

@AndroidEntryPoint
class MainActivity : FragmentActivity() {

    @Inject lateinit var sharePreferences: app.pulse.domain.repository.PulsePrefsStore
    @Inject lateinit var reminderDelivery: app.pulse.android.notify.ReminderDeliveryManager

    @Inject lateinit var repository: app.pulse.domain.repository.PulseRepository

    /** R10-a - biometric App lock: state holder + prompt presenter. */
    @Inject lateinit var appLock: app.pulse.android.security.PulseAppLock

    /** Wave 6 - pulse:// deep links (invite/user/room); consumed by the shell. */
    private val deepLinks = MutableStateFlow<ExternalLinkRequest?>(null)

    /** R10-a - the share-in payload forwarded by ShareInActivity (null = none). */
    private val shareIn = MutableStateFlow<ShareInPayload?>(null)

    /** R10-a - launcher-shortcut tab/action requests (null = none pending). */
    private val shortcutRequest = MutableStateFlow<ShortcutRequest?>(null)

    /** Wave 7 - POST_NOTIFICATIONS launcher (must register before STARTED). */
    private val notificationPermission =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
            // Honest: denial keeps in-app surfaces live, no reminders as push.
        }

    /** Wave 7 reminders due-loop request (30 s foreground, web useReminderDueLoop parity). */
    private var reminderLoopStarted = false

    override fun onStart() {
        super.onStart()
        // R6 - M4: the incoming-attention gate is foreground-only (single
        // activity → this is app-level truth).
        app.pulse.android.notify.IncomingAttention.foreground = true
        OutboxWorker.enqueue(this) // authoritative inbox + exact delivered-alert reconciliation on return
        // Foreground outbox trigger (Wave 0): whatever queued while the app
        // was dead/backgrounded drains the moment the surface is up.
        lifecycleScope.launch { runCatching { repository.flushOutbox() } }
        // R42 - orphaned media cache sweep: camera captures and voice takes
        // too old for any live process to still claim (past the 24h prune
        // grace; the recording journal owns anything more recent) are removed.
        lifecycleScope.launch(kotlinx.coroutines.Dispatchers.IO) {
            runCatching {
                val cutoff = java.lang.System.currentTimeMillis() - 24 * 60 * 60 * 1000L
                java.io.File(cacheDir, "camera").listFiles()?.forEach { f ->
                    if (f.name.startsWith("capture-") && f.lastModified() < cutoff) f.delete()
                }
                // A finalized account-owned take can wait for its original
                // room's occupied attachment slot to become vacant.
                val voiceCutoff = java.lang.System.currentTimeMillis() - 7L * 24 * 60 * 60 * 1000L
                cacheDir.listFiles()?.forEach { f ->
                    val n = f.name
                    if (n.startsWith("voice-") && n.endsWith(".m4a") && f.lastModified() < voiceCutoff) f.delete()
                }
            }
        }
        // Wave 7 - ask for the notifications permission ONCE (API 33+), then
        // run the due-loop: GET ?due=1 → local notification → PATCH firedAt.
        app.pulse.android.notify.ReminderNotifier.ensureChannel(this)
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
        if (!reminderLoopStarted) {
            reminderLoopStarted = true
            lifecycleScope.launch {
                repeatOnLifecycle(Lifecycle.State.STARTED) {
                    while (true) {
                        runCatching {
                            val bound = repository.boundToCurrentAccount()
                            val owner = bound.reminderDeliveryOwner()
                            if (owner != null) {
                                // Full refresh also arms future rows created on another device.
                                val items = bound.reminders(dueOnly = false).getOrThrow().items
                                for (item in items) {
                                    kotlinx.coroutines.currentCoroutineContext().ensureActive()
                                    val at = app.pulse.core.time.PulseTime.epochMs(item.remindAt)
                                    if (item.firedAt != null || at <= 0 || at > System.currentTimeMillis() ||
                                        item.id.startsWith("rem_") && item.conversationId.isBlank()) continue
                                    if (reminderDelivery.deliver(owner, item) == app.pulse.domain.notify.ReminderDeliveryGate.Verdict.ACCEPTED) {
                                        bound.acknowledgeReminderDelivery(item.id)
                                    }
                                }
                            }
                        }
                        delay(30_000)
                    }
                }
            }
        }
    }

    override fun onStop() {
        super.onStop()
        app.pulse.android.notify.IncomingAttention.foreground = false
        if (!isChangingConfigurations) appLock.onHostStopped()
    }

    private val foregroundPresenceVisit = Any()

    override fun onUserInteraction() {
        super.onUserInteraction()
        app.pulse.core.presence.AnuxeveForegroundActivity.interact(foregroundPresenceVisit)
    }

    override fun onPause() {
        app.pulse.core.presence.AnuxeveForegroundActivity.pause(foregroundPresenceVisit)
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        app.pulse.core.presence.AnuxeveForegroundActivity.resume(foregroundPresenceVisit)
        (application as? PulseApplication)?.let {
            it.requestNativeCallAlertRefresh()
            it.refreshPushDevicePolicy()
        }
        // R10-a - App lock: whenever Pulse reaches the foreground while the
        // toggle is on and this session hasn't unlocked, the BiometricPrompt
        // goes up over everything (the Compose gate overlay backs it up).
        appLock.onHostResume(this)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        // R50-e - the modern launch: branded splash (windowSplashScreenBackground
        // carbon) that hands off to Theme.Pulse via postSplashScreenTheme.
        installSplashScreen()
        super.onCreate(savedInstanceState)
        // Activity recreation (low-memory reclaim, "Don't keep activities")
        // replays the LAST delivered intent on onCreate - an unconditional
        // handle would hijack the user back to a stale notification room.
        // Cold starts (null state) and onNewIntent remain the two real entry
        // points for fresh intents.
        if (savedInstanceState == null) handleIntent(intent)
        // R42 - a pending external share from a previous process death
        // re-opens its picker sheet (its bytes/text live in the inbox).
        if (shareIn.value == null) {
            ShareInInbox.load(this).firstOrNull()?.let { entry ->
                shareIn.value = ShareInPayload.from(entry)
            }
        }
        // True edge-to-edge with NO system scrims: the app surface (ambient field)
        // shows behind the status bar AND the navigation bar - the default
        // enableEdgeToEdge() nav scrim is what painted a gray band over the dock.
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.auto(
                android.graphics.Color.TRANSPARENT,
                android.graphics.Color.TRANSPARENT,
            ),
            navigationBarStyle = SystemBarStyle.auto(
                android.graphics.Color.TRANSPARENT,
                android.graphics.Color.TRANSPARENT,
            ),
        )
        setContent {
            // Track native edit menus before navigation can mount a reader.
            app.pulse.ui.rememberNativeReadMenus()
            PulseRoot(
                deepLink = deepLinks.collectAsStateWithLifecycle().value,
                onConsumeDeepLink = { deepLinks.value = null },
                repository = remember(repository) { OfflineDemoMode.reviewRepository(applicationContext, repository) },
                // R10-a - lock gate + share-in + shortcut requests.
                appLock = appLock,
                onRequestUnlock = { appLock.presentPrompt(this) },
                shareInFlow = shareIn,
                onConsumeShareIn = { id -> val current = shareIn.value; if (current?.id == id) shareIn.compareAndSet(current, null) },
                // R42 - only a durable queue success or an explicit remove consumes an inbox entry.
                onShareConsumed = { id ->
                    ShareInInbox.remove(this, id)
                    shareIn.value = ShareInInbox.load(this).firstOrNull()?.let { ShareInPayload.from(it) }
                },
                onShareRemoved = { id ->
                    ShareInInbox.remove(this, id)
                    shareIn.value = ShareInInbox.load(this).firstOrNull()?.let { ShareInPayload.from(it) }
                },
                shortcutFlow = shortcutRequest,
                onConsumeShortcut = { shortcutRequest.value = null },
            )
        }
    }

    override fun onNewIntent(intent: android.content.Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        handleIntent(intent)
    }

    /**
     * R10-a - one landing place for every external intent shape: pulse://
     * deep links (Wave 6), the share-in hand-off from ShareInActivity, and
     * the launcher-shortcut tab/action extras. Unknown shapes stay no-ops.
     */
    private suspend fun persistSharedEntry(kind: String, text: String?, dataUrl: String?, fileName: String?, fileSize: Long?) {
        try {
            val entry = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                ShareInInbox.store(applicationContext, kind, text, dataUrl, fileName, fileSize)
            }
            // An arriving share must not replace the picker while another
            // entry is being sent. It remains in the durable inbox instead.
            shareIn.compareAndSet(null, ShareInPayload.from(entry))
        } catch (cancelled: kotlinx.coroutines.CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            android.widget.Toast.makeText(this, "Couldn't save shared content. Please share again.", android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun handleIntent(intent: android.content.Intent?) {
        val source=intent?.getStringExtra("attentionSource")
        if(app.pulse.domain.model.NativeCallAlert.isNativeSource(source)||intent?.data?.scheme=="pulse-native-call"){
            val alert=app.pulse.domain.model.NativeCallAlert.decode(source,intent?.getStringExtra("kind"),
                intent?.getStringExtra("callId"),intent?.getStringExtra("conversationId"),intent?.getStringExtra("recipientUserId"),
                intent?.getStringExtra("origin"),intent?.getStringExtra("expiresAt")) ?: return
            // Persist only a short-lived digest, not call or account identifiers.
            val used=getSharedPreferences("native-call-alert-taps",android.content.Context.MODE_PRIVATE)
            val now=System.currentTimeMillis()
            val key=alert.identityDigest()
            val current=used.all.filterValues{it is Long && it>now && it-now<=120_000}
            if(current.containsKey(key)||current.size>=128)return
            val write=used.edit()
            for(old in used.all.keys)if(!current.containsKey(old))write.remove(old)
            if(!write.putLong(key,alert.expiresMs).commit())return
            deepLinks.value=ExternalLinkRequest(app.pulse.core.link.PulseDeepLink.Room(alert.roomId),alert.recipient,alert.origin,alert)
            return
        }
        val uriLink = app.pulse.core.link.PulseDeepLink.parse(intent?.dataString)
        val link = uriLink ?: runCatching {
                app.pulse.core.link.PulseDeepLink.notificationRoom(
                    intent?.getStringExtra("kind"),
                    intent?.getStringExtra("conversationId"),
                    intent?.getStringExtra("messageId"),
                )
            }.getOrNull()
        val groupedGateway = if (intent != null && intent.getBooleanExtra(
                app.pulse.android.push.PulseMessageNotifications.GROUP_TAP_EXTRA, false)) {
            if (uriLink !is app.pulse.core.link.PulseDeepLink.Room || uriLink.jumpMessageId != null) return
            app.pulse.android.push.PulseMessageNotifications.groupTapGateway(intent) ?: return
        } else null
        if (link != null) deepLinks.value = ExternalLinkRequest(
            link, intent?.getStringExtra("recipientUserId"), intent?.getStringExtra("origin"),
            messageNotification = link is app.pulse.core.link.PulseDeepLink.Room &&
                (groupedGateway != null || intent?.getBooleanExtra("pulse.messageNotification", false) == true ||
                    intent?.getStringExtra("kind") == "message"),
            groupedNotificationGateway = groupedGateway,
        )
        when (intent?.action) {
            ShareInActivity.ACTION_SHARE_IN -> {
                val text = intent.getStringExtra(ShareInActivity.EXTRA_SHARE_TEXT)
                val stream = ShareInActivity.forwardedStream(intent)
                if (text.isNullOrBlank() && stream == null) {
                    // Unreadable payload - say so and close, no half state.
                    android.widget.Toast.makeText(
                        this,
                        "Couldn't read the shared content",
                        android.widget.Toast.LENGTH_SHORT,
                    ).show()
                } else if (stream == null) {
                    // R42 - text needs no preparation: store it straight into
                    // the durable share-in inbox and open the picker.
                    lifecycleScope.launch {
                        persistSharedEntry("text", text?.takeIf { it.isNotBlank() }, null, null, null)
                    }
                } else {
                    // R42 - eager pre-upload: copy the provider bytes app-private
                    // NOW, while the temporary URI grant is fresh; the sheet then
                    // works from inbox bytes, never from the (revocable) grant.
                    lifecycleScope.launch {
                        val activity = this@MainActivity
                        val mime = runCatching { activity.contentResolver.getType(stream) }.getOrNull()
                        if (mime != null && mime.startsWith("image/")) {
                            val quality = if (mime.equals("image/gif", ignoreCase = true)) null
                                else app.pulse.ui.media.ChatPhotoQuality.from(sharePreferences.chatPhotoQuality.first())
                            app.pulse.ui.media.ImagePreparation.imageToDataUrl(activity, stream, quality).fold(
                                onSuccess = { dataUrl ->
                                    persistSharedEntry("image", null, dataUrl, null, null)
                                },
                                onFailure = {
                                    android.widget.Toast.makeText(activity, "Couldn't read the shared photo", android.widget.Toast.LENGTH_SHORT).show()
                                })
                        } else {
                            app.pulse.feature.chat.MediaSupport.documentToDataUrl(activity, stream).fold(
                                onSuccess = { doc ->
                                    persistSharedEntry("file", null, doc.dataUrl, doc.fileName, doc.sizeBytes)
                                },
                                onFailure = {
                                    android.widget.Toast.makeText(activity, "Couldn't read the shared document", android.widget.Toast.LENGTH_SHORT).show()
                                })
                        }
                    }
                }
            }

            ACTION_SHORTCUT -> {
                shortcutRequest.value = ShortcutRequest(
                    tab = intent.getStringExtra(EXTRA_SHORTCUT_TAB)?.takeIf { it in TAB_ROUTES },
                    action = intent.getStringExtra(EXTRA_SHORTCUT_ACTION),
                )
            }
        }
    }
}

@Composable
fun PulseRoot(
    deepLink: ExternalLinkRequest? = null,
    onConsumeDeepLink: () -> Unit = {},
    // R8 Task 3-c - the repository rides down to the shell so the FCM
    // registration can sync the moment a viewer identity exists.
    repository: app.pulse.domain.repository.PulseRepository,
    session: SessionViewModel = hiltViewModel(),
    // R10-a - biometric App lock gate (covers onboarding, the shell and the
    // share-in sheet alike - the whole UI sits behind it while locked).
    appLock: app.pulse.android.security.PulseAppLock,
    onRequestUnlock: () -> Unit,
    // R10-a - share-in payload + launcher-shortcut requests from the activity.
    shareInFlow: StateFlow<ShareInPayload?>,
    onConsumeShareIn: (String) -> Unit,
    // R42 - inbox consumption: only a durable queue success or the user's
    // explicit Remove consumes a stored share entry.
    onShareConsumed: (String) -> Unit = {},
    onShareRemoved: (String) -> Unit = {},
    shortcutFlow: StateFlow<ShortcutRequest?>,
    onConsumeShortcut: () -> Unit,
) {
    val viewerId by session.viewerId.collectAsStateWithLifecycle()
    val hydrated by session.hydrated.collectAsStateWithLifecycle()
    val fxRaw by session.fxMode.collectAsStateWithLifecycle()
    val darkRaw by session.darkOverride.collectAsStateWithLifecycle()
    val uiThemeRaw by session.uiTheme.collectAsStateWithLifecycle()
    val reduced by session.reducedMotion.collectAsStateWithLifecycle()
    val animationIntensity by session.animationIntensity.collectAsStateWithLifecycle()
    val chatPhotoDownload by session.chatPhotoDownload.collectAsStateWithLifecycle()
    val chatPhotoQuality by session.chatPhotoQuality.collectAsStateWithLifecycle()
    val textSizeFloor by session.textSizeFloor.collectAsStateWithLifecycle()
    val raisedContrast by session.raisedContrast.collectAsStateWithLifecycle()
    val viewerName by session.viewerName.collectAsStateWithLifecycle()
    val viewerColor by session.viewerColor.collectAsStateWithLifecycle()
    val storedBase by session.serverBase.collectAsStateWithLifecycle()
    val accountFlow = remember(repository) { repository.observeAccountRepository() }
    val boundAccount by accountFlow.collectAsStateWithLifecycle(initialValue = repository.boundToCurrentAccount())
    val accountEpoch = boundAccount.attachmentSessionKey()
    val accountReady = !viewerId.isNullOrBlank() && boundAccount.viewerId == viewerId && accountEpoch != null
    // Cold-start race guard (R54): PulseApplication applies the stored gateway
    // asynchronously - if composition lands first, re-apply the persisted base
    // here so the native mirror mounts with the gateway on the very first launch.
    LaunchedEffect(viewerName, storedBase) {
        if (!viewerName.isNullOrBlank() && !app.pulse.core.PulseEndpoints.isConfigured && !storedBase.isNullOrBlank()) {
            app.pulse.core.PulseEndpoints.applyBase(storedBase)
        }
    }

    // R76 - native entry bridges (the retired shells owned these): a
    // pulse://room deep link opens the room once the live cache knows it and
    // launcher tab shortcuts switch tabs cold or warm. User deep links open
    // the profile page, invite codes mount the join sheet, shortcut actions
    // open the composer or search, and share-in mounts the share sheet - all
    // over the mirror, all self-consuming.
    var pendingRoomId by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    var pendingNativeAlert by remember(viewerId,storedBase,accountEpoch){mutableStateOf<app.pulse.domain.model.NativeCallAlert?>(null)}
    var pendingJumpMessageId by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    var pendingMessageNotification by remember(viewerId, storedBase, accountEpoch) { mutableStateOf(false) }
    var pendingGroupedNotificationGateway by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    var pendingUserId by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    var pendingInvite by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    var pendingTab by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<app.pulse.android.mirror.MirrorTab?>(null) }
    var pendingAction by remember(viewerId, storedBase, accountEpoch) { mutableStateOf<String?>(null) }
    LaunchedEffect(deepLink, hydrated, accountReady, viewerId, accountEpoch, storedBase) {
        val request = deepLink ?: return@LaunchedEffect
        if (!hydrated) return@LaunchedEffect
        if ((request.nativeAlert != null || request.messageNotification) && !app.pulse.core.PulseEndpoints.isConfigured && !storedBase.isNullOrBlank())
            app.pulse.core.PulseEndpoints.applyBase(storedBase)
        if (request.messageNotification && !accountReady) return@LaunchedEffect
        if ((request.recipient != null && request.recipient != viewerId) ||
            (request.messageNotification && (request.recipient.isNullOrBlank() ||
                app.pulse.android.push.PushOriginGate.normalize(request.origin) == null)) ||
            (request.nativeAlert?.validFor(viewerId,app.pulse.core.PulseEndpoints.gatewayHttpUrl)==false) ||
            app.pulse.android.push.PushOriginGate.isForeign(request.origin, app.pulse.core.PulseEndpoints.gatewayHttpUrl)) {
            onConsumeDeepLink()
            return@LaunchedEffect
        }
        if (!accountReady) return@LaunchedEffect
        val native=request.nativeAlert
        if(native!=null){
            pendingRoomId=null;pendingJumpMessageId=null;pendingNativeAlert=native
            pendingMessageNotification = false
            pendingGroupedNotificationGateway = null
            onConsumeDeepLink()
            return@LaunchedEffect
        }
        pendingNativeAlert=null
        val link = request.link
        when (link) {
            is app.pulse.core.link.PulseDeepLink.Room -> {
                pendingRoomId = link.conversationId
                pendingJumpMessageId = link.jumpMessageId
                pendingMessageNotification = request.messageNotification
                pendingGroupedNotificationGateway = request.groupedNotificationGateway
            }
            is app.pulse.core.link.PulseDeepLink.User -> pendingUserId = link.userId
            is app.pulse.core.link.PulseDeepLink.Invite -> pendingInvite = link.code
            null -> {}
        }
        onConsumeDeepLink()
    }
    val shortcutRequest = shortcutFlow.collectAsStateWithLifecycle().value
    LaunchedEffect(shortcutRequest, accountReady, accountEpoch) {
        val request = shortcutRequest ?: return@LaunchedEffect
        if (!accountReady) return@LaunchedEffect
        pendingTab = when (request.tab) {
            "chats" -> app.pulse.android.mirror.MirrorTab.Chats
            "hub" -> app.pulse.android.mirror.MirrorTab.Hub
            "profile" -> app.pulse.android.mirror.MirrorTab.Profile
            else -> null
        }
        pendingAction = request.action
        onConsumeShortcut()
    }
    // R2-C item 3 - the selected design language (web pulse.uiTheme.v2).
    val uiTheme = app.pulse.ui.PulseUiTheme.fromId(uiThemeRaw)

    val dark = when (darkRaw) {
        "light" -> false
        "dark" -> true
        else -> isSystemInDarkTheme()
    }

    // Authenticated Mirror surfaces are dark, even when preference-driven
    // forms use light paper. Match system icon ink to the actual visible
    // root rather than always painting a white clock on a light sign-in.
    val appLocked by appLock.locked.collectAsStateWithLifecycle()
    val formInk = !dark && (viewerId == null || appLocked)
    // Mirror's usual dark shell and light Updates canvas share one Activity. The
    // active reader leases only the status icon ink; its dock remains unchanged.
    val readerStatusInk = remember(viewerId, accountEpoch) { mutableStateOf<Boolean?>(null) }
    val updateReaderInk: (Boolean?) -> Unit = remember(readerStatusInk) { { ink -> readerStatusInk.value = ink } }
    val darkStatusIcons = if (viewerId != null && !appLocked) readerStatusInk.value ?: false else formInk
    val view = LocalView.current
    if (!view.isInEditMode) {
        val activity = remember(view) {
            var context = view.context
            while (context is android.content.ContextWrapper && context !is Activity) {
                val base = context.baseContext
                if (base === context) break
                context = base
            }
            context as? Activity
        }
        SideEffect {
            val window = activity?.window ?: return@SideEffect
            WindowCompat.getInsetsController(window, view).apply {
                isAppearanceLightStatusBars = darkStatusIcons
                isAppearanceLightNavigationBars = formInk
            }
        }
    }

    // Boot the live layer (REST refresh + socket join) as soon as identity exists.
    LaunchedEffect(viewerId, hydrated) { if (hydrated) session.bootstrap(viewerId) }

    // R7 item 8 - the session-rotated re-login notice (SessionViewModel sets
    // it when the stored token was rejected) finally reaches the onboarding
    // screen it was always meant for.
    val sessionNotice by session.sessionNotice.collectAsStateWithLifecycle()
    val noticeContext = androidx.compose.ui.platform.LocalContext.current
    LaunchedEffect(sessionNotice) {
        sessionNotice?.let { android.widget.Toast.makeText(noticeContext, it, android.widget.Toast.LENGTH_LONG).show() }
    }


    // Web parity: no viewer identity → the onboarding IS the app (name →
    // live @handle picker). Wait for prefs hydration to avoid a flash.
    val onboarding = hydrated && viewerId == null

    val avatarLoader = remember(boundAccount, accountEpoch, accountReady, appLocked) {
        if (!accountReady || appLocked || accountEpoch == null) null
        else boundAccount.boundProfileAvatar()?.let { signed ->
            val cover = boundAccount.boundProfileCover()
            app.pulse.ui.media.SignedAvatarLoader(
                isCurrent = { signed.attachmentSessionKey() == accountEpoch },
                read = { subject, asset -> signed.readProfileAvatar(subject, asset).getOrNull() },
                cover = { subject, asset -> cover?.readProfileCover(subject, asset)?.getOrNull() },
            )
        }
    }
    androidx.compose.runtime.CompositionLocalProvider(
        app.pulse.ui.media.LocalSignedAvatarLoader provides avatarLoader,
        app.pulse.ui.media.LocalChatPhotoSession provides accountEpoch.takeIf { accountReady && !appLocked },
        app.pulse.feature.chat.LocalChatPhotoRepository provides boundAccount.takeIf { accountReady && !appLocked },
    ) {
    PulseTheme(darkTheme = dark, uiTheme = uiTheme, reducedMotion = reduced,animationIntensity=animationIntensity,chatPhotoDownload=chatPhotoDownload,chatPhotoQuality=chatPhotoQuality,textSizeFloor=textSizeFloor,raisedContrast=raisedContrast) {
        val seasonal = app.pulse.android.mirror.botanicalAppearance(uiTheme) != null
        val pageGround = Modifier.pulseUiThemePageBackground(uiTheme, dark)
        val shellGround = if (seasonal) {
            app.pulse.android.mirror.botanicalSurface(uiTheme, pageGround, dark = dark)
        } else {
            pageGround
        }
        Box(Modifier.fillMaxSize().then(shellGround)) {
            AmbientField(
                mode = FxMode.from(fxRaw),
                dark = dark,
                reducedMotion = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseGentleMotion.current,
                modifier = Modifier.fillMaxSize().alpha(if (seasonal) 0.20f else 1f),
            )

            if (!hydrated) {
                val startupError by session.startupError.collectAsStateWithLifecycle()
                StartupAccountPanel(
                    modifier = Modifier.align(Alignment.Center),
                    loadingTitle = "Opening your saved session…",
                    errorTitle = "Couldn't open the app",
                    error = startupError,
                    actionLabel = "Retry",
                    onAction = session::retryHydration,
                )
            } else if (onboarding && OfflineDemoMode.enabled) {
                OfflineDemoMode.Entry(session)
            } else if (onboarding) {
                OnboardingScreen(
                    sessionNotice = sessionNotice,
                    // R50-a - the connect gate adopts the probed gateway through
                    // the session (PulseEndpoints + prefs persistence).
                    onApplyServerBase = { base -> session.setServerBase(base) },
                )
            } else if (!accountReady) {
                StartupAccountPanel(
                    modifier = Modifier.align(Alignment.Center),
                    loadingTitle = "Opening your account…",
                    errorTitle = "Couldn't open your account",
                    error = sessionNotice,
                    actionLabel = "Sign in again",
                    onAction = session::forgetViewer,
                )
            } else {
                // R76 - the native mirror IS the app on EVERY build: the
                // WebView artboard shell is deleted (user directive - the app
                // is built in Kotlin, never in the web language). The design
                // is lifted 1:1 from the web source, every tap is wired to a
                // real gateway action, and the room header video/phone icons
                // dial real 1:1/group calls through the same call engines.
                androidx.compose.runtime.key(viewerId, storedBase, accountEpoch) {
                val callVm: CallViewModel = hiltViewModel()
                val groupCallVm: GroupCallViewModel = hiltViewModel()
                val roomsVm: VoiceRoomsViewModel = hiltViewModel()
                val noteVm: app.pulse.feature.chat.VoicePlaybackViewModel = hiltViewModel()
                val noteContext = androidx.compose.ui.platform.LocalContext.current
                val liveSurface by roomsVm.surface.collectAsStateWithLifecycle()
                val readCallState by callVm.snapshot.collectAsStateWithLifecycle()
                val readGroupCallState by groupCallVm.snapshot.collectAsStateWithLifecycle()
                val callRefreshContext=androidx.compose.ui.platform.LocalContext.current
                LaunchedEffect(accountEpoch,readCallState.state,readGroupCallState.phase){
                    (callRefreshContext.applicationContext as? PulseApplication)?.requestNativeCallAlertRefresh()
                }
                val readShareIn by shareInFlow.collectAsStateWithLifecycle()
                LaunchedEffect(roomsVm) {
                    roomsVm.audioIssue.collect { issue ->
                        if (issue != null) android.widget.Toast.makeText(noteContext, issue, android.widget.Toast.LENGTH_LONG).show()
                    }
                }
                LaunchedEffect(noteVm) {
                    noteVm.player.notices.collect { android.widget.Toast.makeText(noteContext, it, android.widget.Toast.LENGTH_SHORT).show() }
                }
                LaunchedEffect(viewerId, viewerName, viewerColor, storedBase) {
                    roomsVm.setIdentity(viewerId, viewerName, viewerColor)
                    groupCallVm.setIdentity(viewerId, viewerName, viewerColor)
                }
                var activeCallRoomId by remember { mutableStateOf<String?>(null) }
                var pendingCallPermission by remember { mutableStateOf<Pair<app.pulse.domain.model.Conversation, Boolean>?>(null) }
                var pendingCallPermissionOwner by remember { mutableStateOf<String?>(null) }
                val callPermissions = rememberLauncherForActivityResult(
                    androidx.activity.result.contract.ActivityResultContracts.RequestMultiplePermissions(),
                ) { grants ->
                    val pending = pendingCallPermission
                    val permissionOwner = pendingCallPermissionOwner
                    pendingCallPermission = null
                    pendingCallPermissionOwner = null
                    if (pending != null && permissionOwner != null && repository.attachmentSessionKey() == permissionOwner &&
                        repository.viewerId == viewerId && pending.first.id == activeCallRoomId) {
                        if (grants[android.Manifest.permission.RECORD_AUDIO] == true) {
                            val (convo, video) = pending
                            val kind = if (video) app.pulse.domain.model.CallKind.VIDEO else app.pulse.domain.model.CallKind.VOICE
                            if (convo.isGroupish) {
                                groupCallVm.startCall(kind, convo.title)
                            } else {
                                val peer = convo.members.firstOrNull { it.id != viewerId.orEmpty() }
                                callVm.startOutgoing(peerId = peer?.id ?: convo.otherUserId.orEmpty(), name = convo.title,
                                    color = convo.accentColor, avatar = convo.avatar,
                                    callerName = viewerName.orEmpty().ifBlank { "You" }, kind = kind)
                            }
                        } else android.widget.Toast.makeText(noteContext, "Microphone permission is needed to call.", android.widget.Toast.LENGTH_SHORT).show()
                    }
                }
                LaunchedEffect(groupCallVm) {
                    groupCallVm.notices.collect { android.widget.Toast.makeText(noteContext, it, android.widget.Toast.LENGTH_SHORT).show() }
                }
                androidx.compose.runtime.DisposableEffect(viewerId, storedBase, accountEpoch) {
                    onDispose {
                        // Rotation destroys composition, not the retained session/foreground service.
                        if ((noteContext as? android.app.Activity)?.isChangingConfigurations != true) {
                            noteVm.player.release(); roomsVm.leaveAll(); callVm.hangup(); groupCallVm.leaveCall()
                        }
                    }
                }
                app.pulse.android.mirror.MirrorRoot(
                    onUpdatesStatusInk = updateReaderInk,
                    onOpenLiveRoom = { cid, kind ->
                        when (kind) {
                            app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.VOICE -> roomsVm.openVoice(cid)
                            app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.STAGE -> roomsVm.openStage(cid)
                            app.pulse.feature.voice.VoiceRoomsEngine.RoomKind.SPACE -> roomsVm.openSpace(cid)
                        }
                    },
                    session = session,
                    // Use the live covers for Global Chat's final dispatch check, before recomposition.
                    canReadGlobalChatNow = {
                        !appLock.locked.value && roomsVm.surface.value == null &&
                            callVm.snapshot.value.state == app.pulse.domain.model.CallState.IDLE &&
                            groupCallVm.snapshot.value.phase == app.pulse.feature.calls.GroupCallEngine.UiPhase.IDLE &&
                            groupCallVm.snapshot.value.ring == null && pendingCallPermission == null &&
                            shareInFlow.value == null && pendingInvite == null
                    },
                    readingEnabled = !appLocked && liveSurface == null &&
                        readCallState.state == app.pulse.domain.model.CallState.IDLE &&
                        readGroupCallState.phase == app.pulse.feature.calls.GroupCallEngine.UiPhase.IDLE &&
                        readGroupCallState.ring == null && pendingCallPermission == null && readShareIn == null && pendingInvite == null,
                    repository = repository,
                    onActiveCallRoomChanged = { convo ->
                        activeCallRoomId = convo?.id
                        groupCallVm.setActiveConversation(convo?.takeIf { it.isGroupish }?.id, convo?.title)
                    },
                    onStartCall = { convo, video ->
                        val permissionOwner = repository.attachmentSessionKey()
                        if (pendingCallPermission == null && permissionOwner != null) {
                            pendingCallPermissionOwner = permissionOwner
                            pendingCallPermission = convo to video
                            callPermissions.launch(if (video) arrayOf(android.Manifest.permission.RECORD_AUDIO, android.Manifest.permission.CAMERA)
                                else arrayOf(android.Manifest.permission.RECORD_AUDIO))
                        }
                    },
                    tabRequest = pendingTab,
                    onConsumeTabRequest = { pendingTab = null },
                    pendingRoomId = pendingRoomId,
                    pendingNativeAlert = pendingNativeAlert,
                    allowNativeAlertNavigation = !appLocked,
                    onConsumeNativeAlert = { pendingNativeAlert=null },
                    onConsumePendingRoom = {
                        pendingRoomId = null
                        pendingMessageNotification = false
                        pendingGroupedNotificationGateway = null
                    },
                    pendingMessageNotification = pendingMessageNotification,
                    pendingGroupedNotificationGateway = pendingGroupedNotificationGateway,
                    pendingJumpMessageId = pendingJumpMessageId,
                    onConsumePendingJumpMessage = { pendingJumpMessageId = null },
                    pendingUserId = pendingUserId,
                    onConsumePendingUser = { pendingUserId = null },
                    shortcutAction = pendingAction,
                    onConsumeShortcutAction = { pendingAction = null },
                )
                app.pulse.feature.calls.GroupCallBanner(groupCallVm, Modifier.statusBarsPadding())
                VoiceRoomsOverlay(roomsVm)
                CallOverlay(callVm)
                GroupCallOverlay(groupCallVm)
                // R76 - the same native entry sheets the retired shells used,
                // now mounted over the mirror: share-in hand-off + invite join.
                shareInFlow.collectAsStateWithLifecycle().value?.let { payload ->
                    ShareInSheet(
                        payload = payload,
                        onDismiss = { onConsumeShareIn(payload.id) },
                        onOpenRoom = { id ->
                            if (shareInFlow.value?.id == payload.id) {
                                onConsumeShareIn(payload.id)
                                pendingRoomId = id
                            }
                        },
                        onConsumed = { onShareConsumed(payload.id) },
                        onRemoved = { onShareRemoved(payload.id) },
                    )
                }
                pendingInvite?.let { code ->
                    JoinInviteSheet(
                        code = code,
                        onDismiss = { pendingInvite = null },
                        onOpenRoom = { id ->
                            pendingInvite = null
                            pendingRoomId = id
                        },
                    )
                }
                }
            }

            ParticleBurstHost(
                Modifier.fillMaxSize(),
                reducedMotion = app.pulse.ui.LocalPulseReducedMotion.current || app.pulse.ui.LocalPulseGentleMotion.current,
            )

            // R10-a - the App lock gate draws LAST: a full-screen overlay over
            // onboarding/shell/particles so nothing behind it is reachable.
            if (appLocked) {
                AppLockGate(appLock = appLock, onRequestUnlock = onRequestUnlock)
            }
        }
    }
    }
}

/** App-owned session gates remain themed even before the chat shell is mounted. */
@Composable
private fun StartupAccountPanel(
    loadingTitle: String,
    errorTitle: String,
    error: String?,
    actionLabel: String,
    onAction: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val colors = MaterialTheme.colorScheme
    val shape = RoundedCornerShape(pulseAuthoredChromeDp(24f))
    val reducedMotion = app.pulse.ui.LocalPulseReducedMotion.current
    Column(
        modifier
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .padding(horizontal = pulseAuthoredChromeDp(20f), vertical = pulseAuthoredChromeDp(12f))
            .widthIn(max = pulseAuthoredChromeDp(360f))
            .fillMaxWidth()
            .verticalScroll(rememberScrollState())
            .clip(shape)
            .background(colors.surfaceContainerHigh)
            .border(1.dp, colors.outlineVariant, shape)
            .padding(20.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(pulseAuthoredChromeDp(10f)),
    ) {
        Box(
            Modifier.size(pulseAuthoredChromeDp(48f)).clip(CircleShape).background(colors.primary.copy(alpha = 0.13f)),
            contentAlignment = Alignment.Center,
        ) {
            if (error == null && !reducedMotion) {
                androidx.compose.material3.CircularProgressIndicator(
                    Modifier.size(23.dp), color = colors.primary, strokeWidth = 2.dp,
                )
            } else {
                app.pulse.android.mirror.MirrorLucideIcon(
                    if (error == null) "LLock" else "LRefreshCw",
                    tint = if (error == null) colors.primary else colors.error,
                    modifier = Modifier.size(22.dp),
                )
            }
        }
        Text(
            errorTitle.takeIf { error != null } ?: loadingTitle,
            style = MaterialTheme.typography.titleMedium,
            color = colors.onSurface,
            textAlign = TextAlign.Center,
            modifier = Modifier.semantics { heading() },
        )
        if (error != null) {
            Text(
                error,
                style = MaterialTheme.typography.bodyMedium,
                color = colors.onSurfaceVariant,
                textAlign = TextAlign.Center,
                modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
            )
            androidx.compose.material3.TextButton(
                onClick = onAction,
                modifier = Modifier.heightIn(min = 48.dp),
            ) { Text(actionLabel, color = colors.primary) }
        }
    }
}

/**
 * R10-a - the App lock gate overlay: a full-screen Compose surface that
 * covers EVERYTHING (onboarding, shell, rooms, the share-in sheet) while
 * [PulseAppLock.locked] is true. The system BiometricPrompt is the real
 * gate - this overlay is the honest fallback surface (prompt dismissed,
 * backoff countdown, or a device that lost its credentials), never a fake
 * unlock.
 */
@Composable
private fun AppLockGate(
    appLock: app.pulse.android.security.PulseAppLock,
    onRequestUnlock: () -> Unit,
) {
    val notice by appLock.failureNotice.collectAsStateWithLifecycle()
    val backoffUntilMs by appLock.backoffUntilMs.collectAsStateWithLifecycle()
    val unlockImpossible by appLock.unlockImpossible.collectAsStateWithLifecycle()
    val dark = isPulseDarkTheme()
    val theme = app.pulse.ui.LocalPulseUiTheme.current
    val seasonal = app.pulse.android.mirror.botanicalAppearance(theme) != null
    // The lock owns an opaque surface. Do not blend with the obscured app.
    val lockBase = app.pulse.ui.seasonalModalBase(if (dark) Color(0xFF09090B) else Color(0xFFFAFAFA), dark)
        .copy(alpha = 1f)
    val lockGround = Modifier.background(lockBase)
    val decoratedLock = if (seasonal) app.pulse.android.mirror.botanicalSurface(theme, lockGround, dark = dark) else lockGround
    var nowMs by remember { mutableStateOf(System.currentTimeMillis()) }
    // Live countdown while the post-failure backoff runs.
    LaunchedEffect(backoffUntilMs) {
        while (System.currentTimeMillis() < backoffUntilMs) {
            delay(500)
            nowMs = System.currentTimeMillis()
        }
        nowMs = System.currentTimeMillis()
    }
    val backingOff = nowMs < backoffUntilMs

    Box(
        Modifier
            .fillMaxSize()
            .then(decoratedLock)
            .windowInsetsPadding(WindowInsets.safeDrawing)
            .padding(horizontal = pulseAuthoredChromeDp(28f)),
        contentAlignment = Alignment.Center,
    ) {
        Column(
            modifier = Modifier.widthIn(max = pulseAuthoredChromeDp(360f)).fillMaxWidth()
                .verticalScroll(rememberScrollState()).padding(vertical = pulseAuthoredChromeDp(28f)),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Icon(
                PulseIcons.Lock,
                contentDescription = "Pulse is locked",
                tint = if (theme.isSeasonal) theme.accent(dark) else PulsePalette.Emerald,
                modifier = Modifier.size(pulseAuthoredChromeDp(44f)),
            )
            Spacer(Modifier.height(16.dp))
            Text(
                "Pulse is locked",
                fontSize = pulseAuthoredChromeSp(20f), lineHeight = pulseAuthoredChromeSp(24f),
                softWrap = false, maxLines = 1, overflow = TextOverflow.Ellipsis,
                fontWeight = FontWeight.SemiBold,
                color = MaterialTheme.colorScheme.onBackground,
            )
            Spacer(Modifier.height(6.dp))
            Text(
                "Unlock with your fingerprint, face, or screen lock.",
                fontSize = 13.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            notice?.let { message ->
                Spacer(Modifier.height(14.dp))
                Text(
                    message,
                    fontSize = 13.sp,
                    color = MaterialTheme.colorScheme.error,
                )
            }
            Spacer(Modifier.height(22.dp))
            when {
                // The device has NO credential to verify with - no prompt can
                // ever succeed, so the gate offers the honest way out instead.
                unlockImpossible -> androidx.compose.material3.TextButton(
                    onClick = { appLock.disableWithoutCredentials() },
                    modifier = Modifier.heightIn(min = 48.dp),
                    colors = androidx.compose.material3.ButtonDefaults.textButtonColors(contentColor = MaterialTheme.colorScheme.error),
                ) {
                    Text("Turn off App lock")
                }
                // Max attempts (or a system lockout) - wait out the backoff.
                backingOff -> {
                    val secondsLeft = ((backoffUntilMs - nowMs) / 1000).coerceAtLeast(0)
                    Button(onClick = {}, enabled = false, modifier = Modifier.heightIn(min = 48.dp)) {
                        Text("Try again in ${secondsLeft + 1}s")
                    }
                }
                // Normal path: re-present the system prompt.
                else -> Button(onClick = onRequestUnlock, modifier = Modifier.heightIn(min = 48.dp)) { Text("Unlock") }
            }
        }
    }
}
