package app.pulse.android

import android.app.Application
import app.pulse.core.PulseEndpoints
import app.pulse.data.remote.ManifestEndpoints
import app.pulse.domain.repository.PulsePrefsStore
import app.pulse.ui.update.LiveUpdater
import dagger.hilt.android.HiltAndroidApp
import javax.inject.Inject
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.launch
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull

@HiltAndroidApp
class PulseApplication : Application(), coil.ImageLoaderFactory {

    @Inject lateinit var manifestEndpoints: ManifestEndpoints

    @Inject
    lateinit var prefs: PulsePrefsStore

    @Inject
    lateinit var repository: app.pulse.domain.repository.PulseRepository

    @Inject
    lateinit var appLock: app.pulse.android.security.PulseAppLock

    // R44 section-5 - the app-wide Coil loader attaches the session bearer to
    // every /api/uploads/ fetch so the server's membership/lifetime checks can
    // revoke previously reachable media URLs. Header-less Coil requests (no
    // token yet) keep the documented migration window.
    // R45 re-audit: the token pins to the CONFIGURED GATEWAY ORIGIN, not just
    // the /api/uploads/ path - an external image URL (link previews, legacy
    // absolute paths) whose path happens to start with /api/uploads/ must
    // never receive the session credential. Companion notes: server-side, the
    // co-member avatar/cover grant (media-access.ts) keeps other members'
    // avatars reachable for this loader; leaving the last shared room
    // revokes them.
    @Inject
    lateinit var sessionTokenStore: app.pulse.data.local.SessionTokenStore

    private val storyPhotoPath=Regex("/api/v2/stories/[a-zA-Z0-9_-]{1,128}/media")

    override fun newImageLoader(): coil.ImageLoader =
        coil.ImageLoader.Builder(this)
            .callFactory {
                val ordinary = okhttp3.OkHttpClient.Builder()
                    .addInterceptor { chain ->
                        val request = chain.request()
                        val token = sessionTokenStore.cached
                        // Full-origin pin: scheme + host + port must match the
                        // configured gateway before the bearer rides along.
                        val gateway=PulseEndpoints.gatewayHttpUrl.toHttpUrlOrNull()
                        val target=request.url
                        val toGateway=if(gateway==null||target.scheme!=gateway.scheme||target.host!=gateway.host||target.port!=gateway.port) false
                        else {
                            val base=gateway.encodedPath.trimEnd('/')
                            val relative=target.encodedPath.takeIf{it.startsWith("$base/")}?.removePrefix(base)
                            relative!=null&&(relative.startsWith("/api/uploads/")||storyPhotoPath.matches(relative))
                        }
                        chain.proceed(
                            if (token.isNullOrBlank() || !toGateway) request
                            else request.newBuilder().header("Authorization", "Bearer $token").build(),
                        )
                    }
                    .build()
                ChatPhotoCallFactory(this, ordinary)
            }
            .crossfade(true)
            .build()

    // R8 Task 3-c - OS call integration + group calls start with the process.
    @Inject
    lateinit var telecomCallController: app.pulse.feature.calls.TelecomCallController

    @Inject
    lateinit var groupCallEngine: app.pulse.feature.calls.GroupCallEngine

    private val appScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val callAlertRefresh=kotlinx.coroutines.channels.Channel<Unit>(kotlinx.coroutines.channels.Channel.CONFLATED)
    fun requestNativeCallAlertRefresh(){callAlertRefresh.trySend(Unit)}

    private suspend fun sweepNativeCallAlerts(){
        val repo=repository.boundToCurrentAccount().boundNativeCallAlerts() ?: return
        val owner=repo.viewerId ?: return
        val epoch=repo.attachmentSessionKey() ?: return
        val gateway=PulseEndpoints.gatewayHttpUrl
        fun current()=app.pulse.android.notify.IncomingAttention.foreground &&
            repository.viewerId==owner && repository.attachmentSessionKey()==epoch &&
            repo.attachmentSessionKey()==epoch && PulseEndpoints.gatewayHttpUrl==gateway
        if(!current())return
        val notifier = app.pulse.feature.calls.CallRingNotifier
        val rings = notifier.deliveredNative(this, owner, gateway).sortedBy { it.expiresMs }
        // Retract known expirations before any possibly slow signed read.
        val now = System.currentTimeMillis()
        val (expired, remaining) = rings.partition { it.expiresMs <= now }
        expired.forEach { notifier.retractNative(this, it, ::current) }
        val budget = android.os.SystemClock.elapsedRealtime() + 2_000
        for (alert in remaining) {
            kotlinx.coroutines.currentCoroutineContext().ensureActive()
            if (!current()) return
            val timeLeft = alert.expiresMs - System.currentTimeMillis()
            if (timeLeft <= 0) {
                notifier.retractNative(this, alert, ::current)
                continue
            }
            val budgetLeft = budget - android.os.SystemClock.elapsedRealtime()
            if (budgetLeft < 100) break
            if (timeLeft < 100) continue
            val cap = minOf(900L, timeLeft, budgetLeft)
            val proof = try {
                kotlinx.coroutines.withTimeoutOrNull(cap) { repo.nativeCallAlertState(alert) }
            } catch (_: kotlinx.coroutines.CancellationException) {
                kotlinx.coroutines.currentCoroutineContext().ensureActive()
                return
            } catch (_: Exception) { continue }
            if (!current()) return
            // Only an exact signed response can retract or shorten a live hint.
            if (proof?.isSuccess == true) {
                val until = proof.getOrNull()
                if (until == null) notifier.retractNative(this, alert, ::current)
                else notifier.shortenDeliveredNative(this, alert, until, ::current)
            }
        }
    }

    internal fun refreshPushDevicePolicy() =
        app.pulse.android.push.PulsePush.refreshDevicePolicy(repository)

    private fun retireOldStoryPlaybackFiles() {
        val playbackFile = Regex("""story-video--?[0-9]+[.]mp4""")
        // This is cold-start only: a live viewer has not created a file yet.
        // Cache assets, imported draft videos and directories are not swept.
        cacheDir.listFiles { _, name -> playbackFile.matches(name) }
            ?.filter { it.isFile }
            ?.forEach { it.delete() }
    }

    override fun onCreate() {
        super.onCreate()
        retireOldStoryPlaybackFiles()
        appScope.launch {
            for(signal in callAlertRefresh){
                kotlinx.coroutines.delay(450) // coalesce the signaling burst
                sweepNativeCallAlerts()
            }
        }

        // CI release smoke gate: freeze infinite animations when the smoke
        // artifact requests it (uiautomator idle). Shipping builds: false.
        app.pulse.ui.PulseMotionGate.quiet = BuildConfig.PULSE_QUIET_ANIMS

        // Startup gateway resolution - strict precedence, zero fake hosts:
        //   1. Start OFFLINE (blank base). A static CDN can never serve /api/*
        //      - pointing REST at one is a guaranteed 404, so we simply don't.
        //   2. The user's saved Profile → Connection server address wins.
        //   3. Otherwise the Wave 0 deployment hook: the secure-vault overrides
        //      re-apply instantly, then update-manifest.json is fetched (3s
        //      timeout, silent) and its `gateway` / `socket` fields adopted
        //      when present - ops can publish a live origin without a rebuild.
        //   4. Still nothing → stay offline-first, honestly.
        PulseEndpoints.applyBase(null)

        // R8 Task 3-c - remote push: fail-closed Firebase init (feature stays
        // OFF with empty credentials), then the honest notification channels.
        app.pulse.android.push.PulsePush.init(this)
        app.pulse.android.push.PulsePush.ensureChannels(this)
        val timezoneChanges = object : android.content.BroadcastReceiver() {
            override fun onReceive(context: android.content.Context?, intent: android.content.Intent?) {
                if (intent?.action == android.content.Intent.ACTION_TIMEZONE_CHANGED) refreshPushDevicePolicy()
            }
        }
        androidx.core.content.ContextCompat.registerReceiver(this, timezoneChanges,
            android.content.IntentFilter(android.content.Intent.ACTION_TIMEZONE_CHANGED),
            androidx.core.content.ContextCompat.RECEIVER_NOT_EXPORTED)
        appScope.launch {
            repository.observeConnected().distinctUntilChanged().collect { connected ->
                if (connected) refreshPushDevicePolicy()
            }
        }
        // R9 - the Settings → Notifications "Remote push" row re-runs the FCM
        // registration sync through this domain seam (feature-settings cannot
        // see :app where PulsePush lives).
        app.pulse.domain.push.PulsePushStatus.resyncHook = {
            app.pulse.android.push.PulsePush.syncRegistration(repository, force = true)
        }
        // R14 gap 2 - the Settings "Preview alert" row runs the REAL ding/buzz
        // path (same domain seam as the push row above: feature-settings
        // cannot see :app where IncomingAttention lives).
        app.pulse.domain.notify.PreviewAlertHook.play = { sound, vibrate, style ->
            app.pulse.android.notify.IncomingAttention.previewAlert(this, sound, vibrate, style)
        }
        appScope.launch {
            try {
                prefs.messageAlertStyle.collect { app.pulse.android.notify.IncomingAttention.alertStyle = it }
            } catch (_: java.io.IOException) { /* Preserve system defaults. */ }
        }

        // R50-e - the haptics MASTER GATE: the settings toggle now drives
        // every UI haptic too (rememberGatedHaptics reads this flag). The
        // prefs flow is the single source; the gate defaults to ON.
        appScope.launch {
            prefs.hapticsOn.collect { on ->
                app.pulse.ui.PulseHapticsGate.enabled = on
                app.pulse.android.notify.IncomingAttention.hapticsEnabled = on
            }
        }

        // R8 Task 3-c - Telecom self-managed PhoneAccount registration at app
        // start (idempotent; a refusal is logged and the call paths fall back
        // to the in-app ring + full-screen-notification idiom).
        if (app.pulse.feature.calls.TelecomRegistrar.register(this)) {
            telecomCallController.start()
        } else {
            android.util.Log.i("PulseApp", "Telecom unavailable - calls stay in-app with the notification fallback")
        }

        // R8 Task 3-c - the group-call engine's event collectors live for the
        // whole process (same pattern as the 1:1 CallEngine's init block).
        groupCallEngine.start()

        // Wave 8 - mirror alert prefs for the notification path (quiet hours,
        // reminder sound/vibration). Cheap flow collection, evaluated live.
        appScope.launch {
            repository.pulsePrefs.collect { p ->
                app.pulse.android.notify.ReminderAlertPolicy.soundOn = p.notifSound ?: true
                app.pulse.android.notify.ReminderAlertPolicy.vibrateOn = p.notifVibrate ?: false

            }
        }
        appScope.launch {
            prefs.quietWindow.distinctUntilChanged().collect { (on, start, end) ->
                    val local = app.pulse.android.notify.ReminderAlertPolicy
                    local.quietStart = start
                    local.quietEnd = end
                    local.quietHoursOn = on
                    app.pulse.android.push.PulsePush.updateQuietWindow(repository, on, start, end)
                }
        }
        // R14 - the device-local ding master rides the SAME mirror pattern
        // (web pulse.settings.v1 soundOn - the incoming-ding gate).
        appScope.launch {
            prefs.soundOn.collect { app.pulse.android.notify.ReminderAlertPolicy.deviceSoundOn = it }
        }

        // R6 - M4: incoming-message attention (foreground ding/buzz honoring
        // quiet hours + per-room mute + the Wave-8 sound/vibration prefs).
        // Rides the SAME repository event bus the chats/room surfaces use;
        // the sender/echo/mute gates live inside IncomingAttention.
        appScope.launch {
            repository.events().collect { event ->
                when(event){
                    is app.pulse.domain.repository.PulseEvent.CallSignal ->
                        if(event.signal.event in setOf("call:cancel","call:hangup","call:reject","call:answer"))
                            requestNativeCallAlertRefresh()
                    app.pulse.domain.repository.PulseEvent.NativeCallAlertsChanged -> requestNativeCallAlertRefresh()
                    is app.pulse.domain.repository.PulseEvent.GroupCallSignal ->
                        if(event.signal.event in setOf("gcall:ended","gcall:state","gcall:admission-ended"))
                            requestNativeCallAlertRefresh()
                    else->Unit
                }
                if (event is app.pulse.domain.repository.PulseEvent.MessageReceived) {
                    val target = repository.boundToCurrentAccount()
                    val owner = target.viewerId ?: return@collect
                    val epoch = target.attachmentSessionKey() ?: return@collect
                    val alerts = try { target.pulsePrefs.first() } catch (cancelled: kotlinx.coroutines.CancellationException) {
                        throw cancelled
                    } catch (_: Exception) { app.pulse.protocol.PulseWave8Logic.PRIVATE_DEFAULTS }
                    // Do not read an asynchronously mirrored flag from another
                    // account. Recheck the source after the owned cache read.
                    kotlinx.coroutines.withContext(Dispatchers.Main) {
                        if (target.viewerId == owner && target.attachmentSessionKey() == epoch &&
                            repository.attachmentSessionKey() == epoch && !appLock.locked.value) {
                            app.pulse.android.notify.IncomingAttention.onMessageReceived(
                                this@PulseApplication, event.conversationId, event.message, owner, alerts,
                            )
                        }
                    }
                }
            }
        }
        appScope.launch {
            repository.observeConversations().collect { list ->
                app.pulse.android.notify.IncomingAttention.syncMutes(list)
            }
        }

        if (OfflineDemoMode.enabled) return // No manifest discovery or release installer in the demo.
        appScope.launch {
            val userBase = runCatching { prefs.serverBase.first() }.getOrNull()
            if (!userBase.isNullOrBlank()) {
                // The user's explicit server beats every manifest override.
                PulseEndpoints.applyBase(userBase)
                return@launch
            }
            runCatching { manifestEndpoints.applyPersisted() }
            runCatching { manifestEndpoints.fetchAndApply() }
        }

        // LiveUpdate quiet check - throttled inside, silent on failure, so the
        // update surfaces are ready before the first frame is drawn.
        appScope.launch { runCatching { LiveUpdater.syncFrom(this@PulseApplication) } }
    }
}
