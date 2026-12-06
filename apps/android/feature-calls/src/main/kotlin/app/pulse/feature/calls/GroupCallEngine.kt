package app.pulse.feature.calls

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.os.Handler
import android.os.Looper
import android.util.Log
import androidx.core.content.ContextCompat
import app.pulse.core.PulseEndpoints
import app.pulse.domain.model.CallState
import app.pulse.domain.model.CallKind
import app.pulse.domain.model.GroupCallMember
import app.pulse.domain.model.GroupCallSignalData
import app.pulse.domain.model.GroupCallSignalOut
import app.pulse.domain.repository.PulseEvent
import app.pulse.domain.repository.PulseRepository
import app.pulse.protocol.GroupCallEvents
import app.pulse.protocol.GroupCallMesh
import dagger.hilt.android.qualifiers.ApplicationContext
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import org.json.JSONArray
import org.webrtc.AudioSource
import org.webrtc.AudioTrack
import org.webrtc.Camera2Enumerator
import org.webrtc.CameraVideoCapturer
import org.webrtc.DefaultVideoDecoderFactory
import org.webrtc.DefaultVideoEncoderFactory
import org.webrtc.EglBase
import org.webrtc.IceCandidate
import org.webrtc.MediaConstraints
import org.webrtc.PeerConnection
import org.webrtc.PeerConnectionFactory
import org.webrtc.SdpObserver
import org.webrtc.SessionDescription
import org.webrtc.SurfaceTextureHelper
import org.webrtc.VideoSource
import org.webrtc.VideoTrack
import org.webrtc.audio.JavaAudioDeviceModule

/**
 * R8 Task 3-c - the GROUP call engine: a Kotlin mirror of the web session in
 * src/components/chat/group-call-overlay.tsx (useGroupCallSession), driving
 * the `gcall:*` signaling contract served by the pulse-socket relay.
 *
 * MESH (web-verbatim): between any two members the one with the
 * lexicographically SMALLER id creates the offer ([GroupCallMesh.shouldOffer]);
 * the other answers. One [PeerConnection] per remote member, ONE local audio
 * (and optional video) track feeding all of them, per-peer ICE candidate
 * queues drained once the remote description lands.
 *
 * Joining an ONGOING call NEVER re-rings (joinCall/joinOngoing path); only
 * the starting member POSTs /calls/ring. Teardown happens on gcall:ended,
 * relay disconnect (the server removes us from the roster when our socket
 * dies) and explicit leave - the honest ended/summary cards follow.
 *
 * HARDWARE GATE: mic capture, AEC, camera capture here require
 * physical-device evidence (CODE-VERIFIED ONLY in CI).
 */
@Singleton
class GroupCallEngine @Inject constructor(
    @ApplicationContext private val context: Context,
    private val repo: PulseRepository,
    /** Busy guard - one live call per device (web main-shell.tsx:255-259). */
    private val oneToOne: CallEngine,
) {
    /** The four UI surfaces the web session exposes (web GroupCallUiState). */
    enum class UiPhase { IDLE, JOINING, ACTIVE, ENDED }

    /** One incoming group-call ring (web session.ring). */
    data class Ring(
        val conversationId: String,
        val caller: GroupCallMember,
        val kind: CallKind,
        val title: String,
        val callId: String,
        val expiresAtMs: Long,
    )

    /** Immutable UI snapshot - the single thing the group call overlay renders. */
    data class Snapshot(
        /** The viewer identity (roster self-split for the UI grid). */
        val meId: String = "",
        val phase: UiPhase = UiPhase.IDLE,
        val kind: CallKind = CallKind.VOICE,
        /** The conversation the session is JOINED to (empty while idle). */
        val conversationId: String = "",
        /** Display title of the joined/target conversation (overlay header). */
        val title: String = "",
        /** Roster INCLUDING me, join-ordered (while in the call). */
        val members: List<GroupCallMember> = emptyList(),
        val ring: Ring? = null,
        /** True while the OPEN conversation has a live call I am NOT in. */
        val ongoingElsewhere: Boolean = false,
        val ongoingMembers: List<GroupCallMember> = emptyList(),
        val ongoingKind: CallKind = CallKind.VOICE,
        val ongoingCallId: String? = null,
        /** Non-null = honest glass error card replaces the call UI. */
        val error: String? = null,
        val summary: String? = null,
        val durationSec: Long = 0,
        val micEnabled: Boolean = true,
        val cameraEnabled: Boolean = true,
    )

    private val main = Handler(Looper.getMainLooper())
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)

    private val _snapshot = MutableStateFlow(Snapshot())
    val snapshot: StateFlow<Snapshot> = _snapshot.asStateFlow()

    /** One-shot toast/snackbar copy - surfaced by the shell host (web toasts). */
    private val _notices = MutableSharedFlow<String>(extraBufferCapacity = 8)
    val notices: SharedFlow<String> = _notices.asSharedFlow()

    // video mirrors (renderer flow, same idiom as CallEngine)

    /** Process-lifetime EGL base - the group renderers MUST share this context. */
    private val eglBase: EglBase by lazy { EglBase.create() }
    val eglBaseContext: EglBase.Context get() = eglBase.eglBaseContext

    private val _localVideoTrack = MutableStateFlow<VideoTrack?>(null)
    val localVideoTrack: StateFlow<VideoTrack?> = _localVideoTrack.asStateFlow()

    private val _remoteVideoTracks = MutableStateFlow<Map<String, VideoTrack>>(emptyMap())
    /** Remote video tracks keyed by remote member id (the group video grid). */
    val remoteVideoTracks: StateFlow<Map<String, VideoTrack>> = _remoteVideoTracks.asStateFlow()

    // identity (set by the shell, voice-rooms idiom)

    @Volatile private var meId: String = ""
    @Volatile private var meName: String = "Pulse user"
    @Volatile private var meColor: String = "emerald"

    /** The OPEN conversation - probe target + outsider-banner gate (web openConversationId). */
    @Volatile private var activeConversationId: String = ""
    @Volatile private var activeTitle: String = ""

    /** Mutable mirrors so the signaling collector sees fresh values (web refs). */
    @Volatile private var phase: UiPhase = UiPhase.IDLE
    @Volatile private var kind: CallKind = CallKind.VOICE
    @Volatile private var joinedConvId: String? = null
    @Volatile private var joinedAtMs: Long = 0
    @Volatile private var joinIntent: Boolean = false
    @Volatile private var pendingRing: Ring? = null
    @Volatile private var currentCallId: String = ""
    @Volatile private var relayConnected: Boolean = false
    private var probeJob: Job? = null
    private var generation = 0L
    private var probeRevision = 0L
    private var joinTask: Job? = null
    private var ringTask: Job? = null
    private var callRepository: PulseRepository? = null
    private var expectedJoin: Pair<String, String>? = null
    private var joinAttemptId: String? = null
    private var ringAfterAdmission = false
    private var joinSentAtMs = 0L
    private var ownsForegroundService = false
    private val peerObservers = HashMap<String, GroupPeerObserver>()
    private val negotiating = HashSet<String>()
    private val localSdpSent = HashSet<String>()
    private val pendingLocalIce = HashMap<String, MutableList<GroupCallSignalOut>>()

    private fun ownsCall(ticket: Long): Boolean = generation == ticket && meId.isNotBlank() &&
        repo.viewerId == meId && callRepository?.viewerId == meId &&
        phase in setOf(UiPhase.JOINING, UiPhase.ACTIVE)

    private fun ownsPeer(ticket: Long, peerId: String, pc: PeerConnection): Boolean =
        ownsCall(ticket) && peers[peerId] === pc

    // WebRTC handles
    private var factory: PeerConnectionFactory? = null
    private var adm: JavaAudioDeviceModule? = null
    private var localAudioSource: AudioSource? = null
    private var localAudioTrack: AudioTrack? = null
    private val videoBoost = CallVideoBoost(context, repo)
    private val voiceQuality = CallVoiceQuality(videoBoost)
    private val voiceQualityTasks = mutableMapOf<String, Job>()
    private var videoBoostTask: Job? = null
    private var boostingVideo = false
    private val restoreVideoCaps = mutableMapOf<String, () -> Unit>()
    private var videoCapturer: CameraVideoCapturer? = null
    private var videoSource: VideoSource? = null
    private var videoTextureHelper: SurfaceTextureHelper? = null
    private var localVideoTrackRef: VideoTrack? = null
    private val peers = LinkedHashMap<String, PeerConnection>()
    private val peerRemoteDescSet = HashMap<String, Boolean>()
    private val pendingIce = HashMap<String, MutableList<IceCandidateWire>>()
    private val audio = CallAudioManager(context)
    internal val audioRoute:StateFlow<CallAudioRoute> get()=audio.route
    internal fun toggleSpeaker():Boolean = ownsCall(generation) && audio.toggleSpeaker()

    private var started = false
    val openConversationId: String get() = activeConversationId

    init { oneToOne.groupCallBusy = { phase == UiPhase.JOINING || phase == UiPhase.ACTIVE } }

    // lifecycle

    fun start() {
        if (started) return
        started = true
        audio.onFocusLost = {
            scope.launch {
                leaveCall()
                _notices.tryEmit("Audio interrupted by another app. Rejoin when ready.")
            }
        }
        // gcall:* signal intake - the engine's event side.
        scope.launch {
            repo.events().collect { event ->
                if (event is PulseEvent.GroupCallSignal) onGroupCallSignal(event.signal)
            }
        }
        // Relay drop = the server removed us from the roster (leaveGroupCall
        // runs on socket disconnect) - tear down honestly, never fake a live
        // call. The same flow mirrors connection truth for the offline gate.
        scope.launch {
            repo.observeGroupCallConnected().collect { connected ->
                relayConnected = connected
                if (!connected) onTransportLost()
            }
        }
        // Duration tick (web 1s interval while active).
        scope.launch {
            while (isActive) {
                delay(1_000)
                tick()
            }
        }
    }

    /** The shell tells the engine which conversation is OPEN (room open/close). */
    fun setActiveConversation(conversationId: String?, title: String? = null) {
        if (activeConversationId == conversationId.orEmpty()) { activeTitle = title.orEmpty(); return }
        probeRevision++
        _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false, ongoingMembers = emptyList())
        activeConversationId = conversationId.orEmpty()
        activeTitle = title.orEmpty()
        probeJob?.cancel()
        if (activeConversationId.isNotBlank()) {
            // Web probe parity: fire immediately + every 20s while the room is
            // open and the session is idle.
            val conv = activeConversationId
            probeJob = scope.launch {
                while (isActive && conv == activeConversationId) {
                    probeOngoing(conv)
                    delay(PROBE_INTERVAL_MS)
                }
            }
        }
    }

    fun setIdentity(id: String?, name: String?, color: String?) {
        val next = id.orEmpty()
        if (meId != next) {
            teardownMedia()
            probeRevision++
            probeJob?.cancel()
            activeConversationId = ""
            activeTitle = ""
            pendingRing = null
            phase = UiPhase.IDLE
            _snapshot.value = Snapshot(meId = next)
        }
        meId = next
        meName = name?.takeIf { it.isNotBlank() } ?: "Pulse user"
        meColor = color?.takeIf { it.isNotBlank() } ?: "emerald"
        _snapshot.value = _snapshot.value.copy(meId = meId)
    }

    /**
     * Web probe (group-call-overlay.tsx:621-666): while idle, ask the gateway
     * whether the OPEN conversation has a live call - a late-opening room
     * learns about it without a live ring. Roster including me → clear the
     * banner; roster NOT including me → honest ongoing-banner state.
     */
    private suspend fun probeOngoing(conversationId: String) {
        if (phase != UiPhase.IDLE || joinedConvId != null) return
        val owner = meId
        val revision = probeRevision
        val target = repo.boundToCurrentAccount()
        if (target.viewerId != owner || owner.isBlank()) return
        val probe = try {
            target.probeGroupCallState(conversationId).getOrNull()
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) { null } ?: return
        if (phase != UiPhase.IDLE || joinedConvId != null || activeConversationId != conversationId ||
            meId != owner || repo.viewerId != owner || probeRevision != revision) return
        val roster = probe.members.filter { it.id.isNotBlank() }
        when {
            roster.isEmpty() ->
                _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false, ongoingMembers = emptyList())
            roster.none { it.id == meId } && !probe.callId.isNullOrBlank() ->
                _snapshot.value = _snapshot.value.copy(
                    ongoingElsewhere = true,
                    ongoingMembers = roster,
                    ongoingKind = probe.kind, ongoingCallId = probe.callId,
                )
            else ->
                _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false)
        }
    }

    private fun tick() {
        if (pendingRing?.let { System.currentTimeMillis() >= it.expiresAtMs } == true) dismissRing()
        // Keep the shell's desired identity during bootstrap; adopting a temporary
        // null repository owner here would strand calls until the profile changes.
        if (meId.isNotBlank() && repo.viewerId != meId) { onTransportLost(); return }
        if (phase == UiPhase.JOINING && joinSentAtMs > 0 && System.currentTimeMillis() - joinSentAtMs >= 30_000) {
            leaveCall()
            _snapshot.value = _snapshot.value.copy(summary = "Call could not connect. Try again.")
        }
        val now = _snapshot.value
        if (now.phase != UiPhase.ACTIVE || joinedAtMs <= 0) return
        val elapsed = (System.currentTimeMillis() - joinedAtMs) / 1000
        _snapshot.value = now.copy(durationSec = maxOf(0L, elapsed))
    }

    // public actions (UI surface)

    /**
     * Start a NEW group call in the OPEN conversation (rings everyone).
     * RECORD_AUDIO must already be granted upstream (the honest mic-denied
     * error card is the fallback).
     */
    fun startCall(wanted: CallKind, title: String) {
        startJoin(activeConversationId, wanted, ringOthers = true, title = title)
    }

    /** Join from the incoming ring - the ring already went out, NEVER re-rings. */
    fun joinCall() {
        val target = pendingRing ?: return
        if (System.currentTimeMillis() >= target.expiresAtMs) { dismissRing(); return }
        if (phase != UiPhase.IDLE) return
        startJoin(target.conversationId, target.kind, ringOthers = false, title = target.title, expectedCallId = target.callId)
    }

    /** Silently join the ONGOING call in the open room - never re-rings. */
    fun joinOngoing() {
        if (phase != UiPhase.IDLE) return
        val conv = activeConversationId
        if (conv.isBlank()) return
        val expected = _snapshot.value.ongoingCallId?.takeIf { it.isNotBlank() } ?: return
        if (!_snapshot.value.ongoingElsewhere) return
        startJoin(conv, _snapshot.value.ongoingKind, ringOthers = false, title = activeTitle, expectedCallId = expected)
    }

    fun dismissRing() {
        pendingRing = null
        _snapshot.value = _snapshot.value.copy(ring = null)
    }

    fun ignoreOngoing() {
        _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false)
    }

    /** Leave + honest summary ('You left · M:SS', web leaveCall verbatim). */
    fun leaveCall() {
        val conv = joinedConvId
        val currentPhase = phase
        if (currentPhase != UiPhase.JOINING && currentPhase != UiPhase.ACTIVE) return
        val target = callRepository
        if (conv != null && target != null) {
            val signal = GroupCallSignalOut(event = GroupCallEvents.LEAVE, conversationId = conv, from = meId,
                callId = currentCallId, joinAttemptId = joinAttemptId)
            scope.launch { runCatching { target.emitGroupCall(signal) } }
        }
        val elapsedSec = if (joinedAtMs > 0) (System.currentTimeMillis() - joinedAtMs) / 1000 else 0
        teardownMedia()
        phase = UiPhase.ENDED
        _snapshot.value = _snapshot.value.copy(
            phase = UiPhase.ENDED,
            summary = GroupCallMesh.leaveSummary(elapsedSec),
        )
    }

    fun dismissError() {
        if (phase == UiPhase.JOINING || phase == UiPhase.ACTIVE) return
        phase = UiPhase.IDLE
        _snapshot.value = _snapshot.value.copy(error = null, phase = UiPhase.IDLE)
    }

    fun dismissSummary() {
        if (phase == UiPhase.JOINING || phase == UiPhase.ACTIVE) return
        phase = UiPhase.IDLE
        _snapshot.value = _snapshot.value.copy(summary = null, phase = UiPhase.IDLE)
    }

    /** Mute/unmute the local mic track (web toggleMic - the wire never learns). */
    fun toggleMic(): Boolean {
        if(!ownsCall(generation))return _snapshot.value.micEnabled
        val track=localAudioTrack ?: return _snapshot.value.micEnabled
        val actual=runCatching{
            track.setEnabled(!track.enabled())
            track.enabled()
        }.getOrNull() ?: return _snapshot.value.micEnabled
        _snapshot.value = _snapshot.value.copy(micEnabled=actual)
        return actual
    }

    /** Camera toggle (web toggleCamera - track.enabled flip, video kind only). */
    fun toggleCamera(): Boolean {
        if (!ownsCall(generation) || kind != CallKind.VIDEO || localVideoTrackRef == null) return _snapshot.value.cameraEnabled
        val next = !localVideoTrackRef!!.enabled()
        runCatching { localVideoTrackRef?.setEnabled(next) }
        _snapshot.value = _snapshot.value.copy(cameraEnabled = next)
        return next
    }

    /** Front ⇄ back flip - honest no-op without an attached camera. */
    fun switchCamera(): Boolean {
        val capturer = videoCapturer ?: return false
        if (localVideoTrackRef == null) return false
        if (!boostingVideo) return runCatching { capturer.switchCamera(null); true }.getOrDefault(false)
        downshiftVideoBoost(capturer, restart = false)
        val completion = object : CameraVideoCapturer.CameraSwitchHandler {
            override fun onCameraSwitchDone(isFrontCamera: Boolean) = finish()
            override fun onCameraSwitchError(errorDescription: String?) = finish()
            private fun finish() {
                scope.launch {
                    if (videoCapturer === capturer) runCatching {
                        capturer.changeCaptureFormat(CallVideoPolicy.VIDEO_WIDTH, CallVideoPolicy.VIDEO_HEIGHT, CallVideoPolicy.VIDEO_FPS)
                    }
                }
            }
        }
        return runCatching { capturer.switchCamera(completion); true }.getOrElse {
            if (videoCapturer === capturer) runCatching {
                capturer.changeCaptureFormat(CallVideoPolicy.VIDEO_WIDTH, CallVideoPolicy.VIDEO_HEIGHT, CallVideoPolicy.VIDEO_FPS)
            }
            false
        }
    }

    // the join path (web startJoin verbatim)

    private fun startJoin(targetConvId: String, wanted: CallKind, ringOthers: Boolean, title: String, expectedCallId: String? = null) {
        if (targetConvId.isBlank()) return
        if (phase != UiPhase.IDLE) return
        if (meId.isBlank()) {
            _notices.tryEmit("Finish setting up your identity first")
            return
        }
        if (oneToOne.snapshot.value.state != CallState.IDLE) {
            // Web parity (main-shell.tsx:255-259): one live call at a time.
            _notices.tryEmit("Finish the current call first")
            return
        }
        if (!relayConnected || repo.viewerId != meId) {
            _notices.tryEmit("You are offline - calls need a connection")
            return
        }
        val target = repo.boundToCurrentAccount()
        if (target.viewerId != meId) return
        callRepository = target
        val ticket = ++generation
        val attempt = java.util.UUID.randomUUID().toString()
        joinAttemptId = attempt
        probeRevision++
        joinIntent = true
        expectedJoin = expectedCallId?.let { targetConvId to it }
        kind = wanted
        phase = UiPhase.JOINING
        _snapshot.value = _snapshot.value.copy(
            meId = meId,
            phase = UiPhase.JOINING,
            kind = wanted,
            conversationId = targetConvId,
            title = title,
            error = null,
            summary = null,
            ring = null,
            durationSec = 0,
            micEnabled = true,
        )
        pendingRing = null
        joinTask = scope.launch {
            try {
                if (!ownsCall(ticket) || !relayConnected) return@launch
                val proof = if (wanted == CallKind.VIDEO && ringOthers &&
                    ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED)
                    videoBoost.prime() else null
                if (!ownsCall(ticket) || !relayConnected) return@launch
                acquireMedia(wanted, proof)
                if (!ownsCall(ticket) || !relayConnected) { onTransportLost(); return@launch }
                joinedConvId = targetConvId
                ringAfterAdmission = ringOthers
                joinSentAtMs = System.currentTimeMillis()
                emitSignal(GroupCallSignalOut(event = GroupCallEvents.JOIN, conversationId = targetConvId, expectedCallId = expectedCallId, joinAttemptId = attempt,
                    kind = kind, user = GroupCallMember(id = meId, name = meName, color = meColor, avatar = null)))
            } catch (cancelled: CancellationException) {
                throw cancelled
            } catch (e: Exception) {
                if (!ownsCall(ticket)) return@launch
                Log.w(TAG, "group call setup failed", e)
                teardownMedia()
                phase = UiPhase.IDLE
                _snapshot.value = _snapshot.value.copy(phase = UiPhase.IDLE,
                    error = if (e is SecurityException) GroupCallMesh.MIC_DENIED_ERROR
                        else "Could not start the call. Check your connection and audio, then try again.")
            }
        }
    }

    /**
     * Mic (+ camera when wanted) capture - web acquireMedia parity. Camera
     * failure NEVER fails the join: the call degrades to voice honestly
     * (web toast 'Camera unavailable - joining as a voice call').
     */
    private fun acquireMedia(wanted: CallKind, proof: CallVideoBoost.Proof?) {
        if (ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            throw SecurityException("Microphone permission denied")
        }
        check(audio.acquire()) { "Audio is unavailable or in use by another live session." }
        ensureFactory()
        if (localAudioTrack == null) {
            val constraints = MediaConstraints().apply {
                mandatory.add(MediaConstraints.KeyValuePair("googEchoCancellation", "true"))
                mandatory.add(MediaConstraints.KeyValuePair("googNoiseSuppression", "true"))
            }
            val source = factory?.createAudioSource(constraints) ?: error("no audio source")
            localAudioSource = source
            val track = factory?.createAudioTrack("pulse-group-mic", source) ?: error("no audio track")
            localAudioTrack = track
        }
        runCatching { localAudioTrack?.setEnabled(true) }

        if (wanted == CallKind.VIDEO && !attachLocalVideo(proof)) {
            Log.w(TAG, "camera unavailable - joining as a voice call")
            _notices.tryEmit("Camera unavailable - joining as a voice call")
            kind = CallKind.VOICE
            _snapshot.value = _snapshot.value.copy(kind = CallKind.VOICE, cameraEnabled = false)
        }
        _snapshot.value = _snapshot.value.copy(micEnabled = true, cameraEnabled = localVideoTrackRef != null)

        // Keep mic capture alive while the app is backgrounded (the app's
        // existing foreground-service idiom, shared with the 1:1 engine).
        CallForegroundService.ensureChannel(context)
        val label = _snapshot.value.title.ifBlank { "Group call" }
        ownsForegroundService = true
        CallForegroundService.start(context, label, video = kind == CallKind.VIDEO && localVideoTrackRef != null)
    }

    // signaling intake (web handleGroupCallEvent verbatim)

    private fun onGroupCallSignal(s: GroupCallSignalData) {
        if (meId.isBlank() || repo.viewerId != meId) return
        when (s.event) {
            GroupCallEvents.RING -> {
                val deadline = groupRingDeadline(s, System.currentTimeMillis()) ?: return
                // An incoming invitation already owns the single answer surface.
                if (pendingRing != null) return
                val convId = s.conversationId
                if (convId.isBlank()) return
                val ring = Ring(
                    conversationId = convId,
                    caller = GroupCallMember(
                        id = s.from,
                        name = s.callerName ?: "Someone",
                        color = s.callerColor ?: "emerald",
                        avatar = s.callerAvatar,
                    ),
                    kind = s.kind,
                    title = s.title.orEmpty(), callId = s.callId, expiresAtMs = deadline,
                )
                // Only ring when idle - a participant never sees their own ring.
                val idle = phase == UiPhase.IDLE && joinedConvId == null && oneToOne.snapshot.value.state == CallState.IDLE
                if (GroupCallMesh.shouldShowRing(sessionIdle = idle, fromSelf = ring.caller.id == meId)) {
                    pendingRing = ring
                    _snapshot.value = _snapshot.value.copy(ring = ring)
                }
            }

            GroupCallEvents.STATE -> {
                val convId = s.conversationId
                if (convId.isBlank()) return
                val joined = joinedConvId
                val memberPath = joined != null && convId == joined
                val outsiderPath = convId == activeConversationId && joined == null
                if (!memberPath && !outsiderPath) return
                val roster = s.members.filter { it.id.isNotBlank() }
                val iAmMember = roster.any { it.id == meId }
                if (memberPath && expectedJoin?.second?.let { it != s.callId } == true) return
                if (memberPath && (s.callId.isBlank() || (currentCallId.isNotBlank() && s.callId != currentCallId))) return
                if (memberPath && !iAmMember) {
                    teardownMedia()
                    phase = UiPhase.ENDED
                    _snapshot.value = _snapshot.value.copy(phase = phase, summary = "You are no longer in this call")
                    return
                }
                probeRevision++
                if (memberPath && GroupCallMesh.shouldSyncRoster(iAmMember)) {
                    _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false)
                    applyRoster(roster, convId, s.callId)
                } else if (GroupCallMesh.shouldShowOngoing(
                        iAmMember = iAmMember,
                        sessionIdle = phase == UiPhase.IDLE,
                        notJoinedElsewhere = joined == null,
                    )
                ) {
                    _snapshot.value = _snapshot.value.copy(
                        ongoingElsewhere = roster.isNotEmpty() && s.callId.isNotBlank(),
                        ongoingMembers = roster,
                        ongoingKind = s.kind, ongoingCallId = s.callId.takeIf { it.isNotBlank() },
                    )
                } else if (outsiderPath && phase == UiPhase.IDLE) {
                    _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false, ongoingMembers = emptyList())
                }
            }

            GroupCallEvents.OFFER -> handleOffer(s)
            GroupCallEvents.ANSWER -> handleAnswer(s)
            GroupCallEvents.ICE -> handleIce(s)

            "gcall:admission-ended" -> {
                if (matchesGroupCall(s, joinedConvId, currentCallId) &&
                    matchesPendingGroupAttempt(s, joinedConvId, joinAttemptId)) {
                    teardownMedia()
                    phase = UiPhase.ENDED
                    _snapshot.value = _snapshot.value.copy(phase = phase, summary =
                        if (s.reason == "call_ended") "Call ended" else "This device is no longer in the call")
                }
            }

            GroupCallEvents.ENDED -> {
                // Admission replies must never fall through to call-wide end
                // handling: a newer attempt may target the very same call ID.
                if (s.joinAttemptId != null) {
                    if (phase == UiPhase.JOINING && matchesPendingGroupAttempt(s, joinedConvId, joinAttemptId)) {
                        teardownMedia()
                        phase = UiPhase.ENDED
                        _snapshot.value = _snapshot.value.copy(phase = phase, summary = "This call is not available to join")
                    }
                    return
                }
                val pending = expectedJoin
                if (phase == UiPhase.JOINING && pending != null && matchesGroupCall(s, pending.first, pending.second)) {
                    teardownMedia()
                    phase = UiPhase.ENDED
                    _snapshot.value = _snapshot.value.copy(phase = phase, summary = "This call is no longer available")
                }
                pendingRing?.let { if (matchesGroupCall(s, it.conversationId, it.callId)) dismissRing() }
                if (matchesGroupCall(s, joinedConvId, currentCallId)) {
                    teardownMedia()
                    phase = UiPhase.ENDED
                    _snapshot.value = _snapshot.value.copy(phase = UiPhase.ENDED, summary = when (s.reason) {
                        "membership-revoked" -> "You no longer have access to this call"
                        "access-unavailable" -> "Call access could not be verified"
                        else -> "Call ended"
                    })
                }
                if (s.conversationId == activeConversationId && s.callId == _snapshot.value.ongoingCallId) {
                    _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false, ongoingMembers = emptyList(), ongoingCallId = null)
                }
            }

            GroupCallEvents.FULL -> {
                if (joinIntent && phase == UiPhase.JOINING && matchesPendingGroupAttempt(s, joinedConvId, joinAttemptId)) {
                    teardownMedia()
                    phase = UiPhase.IDLE
                    _snapshot.value = _snapshot.value.copy(phase = UiPhase.IDLE)
                    _notices.tryEmit(GroupCallMesh.FULL_ERROR)
                }
            }
        }
    }

    /**
     * Roster sync for a call I'm in ([GroupCallMesh.planRoster] carries the
     * web-verbatim decision table): departed peers close, new lower-id peers
     * get my offer, higher-id peers will offer me.
     */
    private fun applyRoster(roster: List<GroupCallMember>, rosterConvId: String, callId: String) {
        val previous = _snapshot.value.members.associateBy { it.id }
        for (peer in roster) {
            val version = previous[peer.id]?.participantVersion
            if (peer.id != meId && version != null && peer.participantVersion != null && version != peer.participantVersion) {
                closePeer(peer.id)
            }
        }
        _snapshot.value = _snapshot.value.copy(members = roster, ongoingMembers = roster)

        val plan = GroupCallMesh.planRoster(meId, roster.map { it.id }, peers.keys)
        for (peerId in plan.departedPeerIds) {
            closePeer(peerId)
        }

        if (joinedAtMs == 0L) {
            joinedAtMs = System.currentTimeMillis()
            _snapshot.value = _snapshot.value.copy(durationSec = 0)
        }
        if (phase == UiPhase.JOINING) {
            phase = UiPhase.ACTIVE
            _snapshot.value = _snapshot.value.copy(phase = UiPhase.ACTIVE)
        }
        if (callId.isNotBlank()) currentCallId = callId
        expectedJoin = null
        joinSentAtMs = 0L
        if (ringAfterAdmission) {
            ringAfterAdmission = false
            val ticket = generation
            val target = callRepository
            val resolved = kind
            ringTask = scope.launch {
                if (!ownsCall(ticket) || target == null) return@launch
                try {
                    target.postGroupCallRing(rosterConvId, resolved, callId).getOrThrow()
                } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) { if (ownsCall(ticket)) _notices.tryEmit("Could not ring other members") }
            }
        }
        val ticket = generation
        for (peerId in plan.offerToPeerIds) {
            scope.launch { createOfferTo(peerId, rosterConvId, ticket) }
        }
    }

    private suspend fun createOfferTo(peerId: String, rosterConvId: String, ticket: Long) {
        if (!ownsCall(ticket) || joinedConvId != rosterConvId || peerId in negotiating || peerId in localSdpSent) return
        if (_snapshot.value.members.none { it.id == peerId }) return
        val pc = runCatching { ensurePeerConnection(peerId) }.getOrElse {
            _notices.tryEmit("Could not connect to a call member. Leave and rejoin to retry."); return
        }
        negotiating.add(peerId)
        try {
            val offer = createSdp(pc, isOffer = true)
            if (!ownsPeer(ticket, peerId, pc)) return
            setSdp(pc, SessionDescription.Type.OFFER, offer, local = true)
            if (!ownsPeer(ticket, peerId, pc)) return
            emitSignal(GroupCallSignalOut(event = GroupCallEvents.OFFER, conversationId = rosterConvId,
                callId = currentCallId, from = meId, to = peerId, kind = kind, sdp = offer))
            if (!ownsPeer(ticket, peerId, pc)) return
            flushLocalIce(peerId, pc, ticket)
        } catch (cancelled: CancellationException) { throw cancelled } catch (e: Exception) { failPeer(ticket, peerId, pc, e) } finally { if (ownsPeer(ticket, peerId, pc)) negotiating.remove(peerId) }
    }

    private fun failPeer(ticket: Long, peerId: String, pc: PeerConnection, error: Exception) {
        if (!ownsPeer(ticket, peerId, pc)) return
        Log.w(TAG, "group peer setup failed", error)
        closePeer(peerId)
        _notices.tryEmit("Could not connect to a call member. Leave and rejoin to retry.")
    }

    private suspend fun setSdp(pc: PeerConnection, type: SessionDescription.Type, sdp: String, local: Boolean): Unit =
        suspendCancellableCoroutine { continuation ->
            val observer = object : SdpObserver {
                override fun onCreateSuccess(desc: SessionDescription) = Unit
                override fun onCreateFailure(error: String?) = Unit
                override fun onSetSuccess() {
                    if (continuation.isActive) continuation.resumeWith(Result.success(Unit))
                }
                override fun onSetFailure(error: String?) {
                    if (continuation.isActive) continuation.resumeWith(Result.failure(IllegalStateException(error ?: "SDP failed")))
                }
            }
            val description = SessionDescription(type, sdp)
            if (local) pc.setLocalDescription(observer, description) else pc.setRemoteDescription(observer, description)
        }

    /** createOffer/createAnswer bridged to a suspend point. */
    private suspend fun createSdp(pc: PeerConnection, isOffer: Boolean): String =
        suspendCancellableCoroutine { cont ->
            val observer = object : SdpObserver {
                override fun onCreateSuccess(desc: SessionDescription) {
                    if (cont.isActive) cont.resumeWith(Result.success(desc.description))
                }

                override fun onSetSuccess() = Unit
                override fun onCreateFailure(error: String?) {
                    if (cont.isActive) cont.resumeWith(Result.failure(IllegalStateException(error ?: "sdp error")))
                }

                override fun onSetFailure(error: String?) = Unit
            }
            if (isOffer) pc.createOffer(observer, MediaConstraints()) else pc.createAnswer(observer, MediaConstraints())
        }

    private fun acceptsPeerSignal(signal: GroupCallSignalData): Boolean =
        matchesGroupPeerSignal(signal, joinedConvId, currentCallId, meId, _snapshot.value.members.map { it.id })

    private fun handleOffer(s: GroupCallSignalData) {
        val from = s.from
        val sdp = s.sdp
        if (!acceptsPeerSignal(s) || !GroupCallMesh.shouldOffer(from, meId) || sdp.isNullOrBlank()) return
        val ticket = generation
        scope.launch {
            if (!ownsCall(ticket) || from in negotiating || peerRemoteDescSet[from] == true) return@launch
            val pc = runCatching { ensurePeerConnection(from) }.getOrElse {
                _notices.tryEmit("Could not connect to a call member. Leave and rejoin to retry."); return@launch
            }
            negotiating.add(from)
            try {
                setSdp(pc, SessionDescription.Type.OFFER, sdp, local = false)
                if (!ownsPeer(ticket, from, pc)) return@launch
                peerRemoteDescSet[from] = true
                drainPendingIce(from, pc)
                val answer = createSdp(pc, isOffer = false)
                if (!ownsPeer(ticket, from, pc)) return@launch
                setSdp(pc, SessionDescription.Type.ANSWER, answer, local = true)
                if (!ownsPeer(ticket, from, pc)) return@launch
                emitSignal(GroupCallSignalOut(event = GroupCallEvents.ANSWER, conversationId = s.conversationId,
                    callId = s.callId, from = meId, to = from, sdp = answer))
                if (!ownsPeer(ticket, from, pc)) return@launch
                flushLocalIce(from, pc, ticket)
            } catch (cancelled: CancellationException) { throw cancelled } catch (e: Exception) { failPeer(ticket, from, pc, e) } finally { if (ownsPeer(ticket, from, pc)) negotiating.remove(from) }
        }
    }

    private fun handleAnswer(s: GroupCallSignalData) {
        val from = s.from
        val sdp = s.sdp
        if (!acceptsPeerSignal(s) || !GroupCallMesh.shouldOffer(meId, from) || sdp.isNullOrBlank()) return
        val pc = peers[from] ?: return
        val ticket = generation
        scope.launch {
            if (!ownsPeer(ticket, from, pc) || from in negotiating || from !in localSdpSent || peerRemoteDescSet[from] == true) return@launch
            negotiating.add(from)
            try {
                setSdp(pc, SessionDescription.Type.ANSWER, sdp, local = false)
                if (!ownsPeer(ticket, from, pc)) return@launch
                peerRemoteDescSet[from] = true
                drainPendingIce(from, pc)
            } catch (cancelled: CancellationException) { throw cancelled } catch (e: Exception) { failPeer(ticket, from, pc, e) } finally { if (ownsPeer(ticket, from, pc)) negotiating.remove(from) }
        }
    }

    private fun handleIce(s: GroupCallSignalData) {
        val from = s.from
        val candidate = s.candidate
        if (!acceptsPeerSignal(s) || candidate.isNullOrBlank()) return
        val pc = peers[from]
        if (pc != null && peerRemoteDescSet[from] == true) {
            runCatching { pc.addIceCandidate(IceCandidate(s.sdpMid, s.sdpMLineIndex ?: 0, candidate)) }
            return
        }
        val pending = pendingIce.getOrPut(from) { mutableListOf() }
        if (pending.size < 256) pending.add(IceCandidateWire(candidate, s.sdpMid, s.sdpMLineIndex ?: 0))
    }

    private suspend fun flushLocalIce(peerId: String, pc: PeerConnection, ticket: Long) {
        localSdpSent.add(peerId)
        val queued = pendingLocalIce.remove(peerId).orEmpty()
        for (signal in queued) {
            if (!ownsPeer(ticket, peerId, pc)) return
            emitSignal(signal)
        }
    }

    private fun drainPendingIce(peerId: String, pc: PeerConnection) {
        val queue = pendingIce[peerId] ?: return
        for (wire in queue) {
            runCatching { pc.addIceCandidate(IceCandidate(wire.sdpMid, wire.sdpMLineIndex, wire.candidate)) }
        }
        queue.clear()
        pendingIce.remove(peerId)
    }

    /**
     * The relay died - the server already removed us from the roster
     * (leaveGroupCall fires on socket disconnect server-side). Honest end.
     */
    private fun onTransportLost() {
        dismissRing()
        probeRevision++
        _snapshot.value = _snapshot.value.copy(ongoingElsewhere = false, ongoingMembers = emptyList())
        if (phase == UiPhase.JOINING || phase == UiPhase.ACTIVE) {
            teardownMedia()
            phase = UiPhase.ENDED
            _snapshot.value = _snapshot.value.copy(
                phase = UiPhase.ENDED,
                summary = "Connection lost",
                error = null,
            )
        } else if (phase == UiPhase.IDLE) {
            // A join in flight never became real - reset quietly to idle.
            teardownMedia()
            _snapshot.value = _snapshot.value.copy(phase = UiPhase.IDLE)
        }
    }

    // peer connections

    private fun ensurePeerConnection(peerId: String): PeerConnection {
        check(ownsCall(generation) && joinedConvId != null && _snapshot.value.members.any { it.id == peerId }) { "Peer is no longer in this call" }
        peers[peerId]?.let { return it }
        ensureFactory()
        val factoryNow = factory ?: error("no peer connection factory")
        val relayOnly = callRepository?.requiresGroupCallRelay() == true
        val rtcConfig = PeerConnection.RTCConfiguration(iceServers(relayOnly)).apply {
            if (relayOnly) iceTransportsType = PeerConnection.IceTransportsType.RELAY
            sdpSemantics = PeerConnection.SdpSemantics.UNIFIED_PLAN
            continualGatheringPolicy = PeerConnection.ContinualGatheringPolicy.GATHER_CONTINUALLY
        }
        val observer = GroupPeerObserver(peerId, checkNotNull(joinedConvId), generation)
        val pc = factoryNow.createPeerConnection(rtcConfig, observer)
            ?: error("peer connection creation failed for $peerId")
        peers[peerId] = pc
        peerObservers[peerId] = observer
        peerRemoteDescSet[peerId] = false
        try {
            localAudioTrack?.let {
                val sender = pc.addTrack(it, listOf("pulse-group-audio"))
                val ticket = generation
                if (sender != null && kind == CallKind.VOICE && peers.size <= 2) {
                    voiceQualityTasks[peerId] = voiceQuality.observe(scope, pc, sender,
                        owned = { ownsPeer(ticket, peerId, pc) },
                        voiceRoute = { peers.size <= 2 && _snapshot.value.members.size <= 3 &&
                            audio.route.value.output in setOf(CallOutput.SPEAKER, CallOutput.RECEIVER) })
                }
            }
            localVideoTrackRef?.let {
                if (boostingVideo && peers.size > 2) videoCapturer?.let { downshiftVideoBoost(it) }
                val sender = pc.addTrack(it, listOf("pulse-group-video"))
                if (boostingVideo) CallVideoBoost.cap(sender, 1_600_000)?.let { reset -> restoreVideoCaps[peerId] = reset }
            }
        } catch (error: Exception) { closePeer(peerId); throw error }
        return pc
    }

    /**
     * ICE servers - the same deployment-manifest override the 1:1 engine
     * uses ([PulseEndpoints.iceServersJson]); built-in Google STUN otherwise.
     */
    private fun iceServers(relayOnly: Boolean): List<PeerConnection.IceServer> {
        val raw = if (relayOnly) checkNotNull(callRepository?.callIceServersJson()) else PulseEndpoints.iceServersJson
        if (raw.isNotBlank()) {
            runCatching {
                val arr = JSONArray(raw)
                val servers = (0 until arr.length()).mapNotNull { i ->
                    val o = arr.optJSONObject(i) ?: return@mapNotNull null
                    val urls: List<String> = when (val u = o.opt("urls")) {
                        is JSONArray -> (0 until u.length()).mapNotNull { j ->
                            u.optString(j).takeIf { it.isNotBlank() }
                        }
                        is String -> listOfNotNull(u.takeIf { it.isNotBlank() })
                        else -> return@mapNotNull null
                    }
                    if (urls.isEmpty()) return@mapNotNull null
                    val builder = PeerConnection.IceServer.builder(urls)
                    if (o.has("username") && !o.isNull("username")) builder.setUsername(o.getString("username"))
                    if (o.has("credential") && !o.isNull("credential")) builder.setPassword(o.getString("credential"))
                    builder.createIceServer()
                }
                if (servers.isNotEmpty()) return servers
            }.onFailure { Log.w(TAG, "manifest ice parse failed; keeping built-in STUN", it) }
        }
        check(!relayOnly) { "The gateway did not provide TURN servers." }
        return listOf(
            PeerConnection.IceServer.builder("stun:stun.l.google.com:19302").createIceServer(),
            PeerConnection.IceServer.builder("stun:stun1.l.google.com:19302").createIceServer(),
        )
    }

    private fun ensureFactory() {
        if (factory != null) return
        PeerConnectionFactory.initialize(
            PeerConnectionFactory.InitializationOptions.builder(context)
                .setEnableInternalTracer(false)
                .createInitializationOptions(),
        )
        val module = JavaAudioDeviceModule.builder(context)
            .setUseHardwareAcousticEchoCanceler(true)
            .setUseHardwareNoiseSuppressor(true)
            .createAudioDeviceModule()
        adm = module
        factory = PeerConnectionFactory.builder()
            .setAudioDeviceModule(module)
            .setVideoEncoderFactory(DefaultVideoEncoderFactory(eglBaseContext, true, true))
            .setVideoDecoderFactory(DefaultVideoDecoderFactory(eglBaseContext))
            .createPeerConnectionFactory()
    }

    /** Front camera first (web default), any camera as fallback. */
    private fun createCapturer(proof: CallVideoBoost.Proof?): Pair<CameraVideoCapturer, Boolean>? {
        val enumerator = Camera2Enumerator(context)
        val front = enumerator.deviceNames.firstOrNull { enumerator.isFrontFacing(it) }
        val name = front ?: enumerator.deviceNames.firstOrNull() ?: return null
        val enhanced = videoBoost.canStart(proof, enumerator, name)
        var opened: CameraVideoCapturer? = null
        val failures = if (enhanced) videoBoost.fallbackOnCameraFailure(scope) {
            opened?.let { downshiftVideoBoost(it) }
        } else null
        val capturer = runCatching { enumerator.createCapturer(name, failures) }.getOrNull() ?: return null
        opened = capturer
        return capturer to enhanced
    }

    /**
     * REAL camera capture start - returns false when no camera exists / the
     * start fails (the join continues voice-only, never rethrows).
     */
    private fun attachLocalVideo(proof: CallVideoBoost.Proof?): Boolean {
        if (localVideoTrackRef != null) return true
        val factoryNow = factory ?: return false
        if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            return false
        }
        val (capturer, enhanced) = createCapturer(proof) ?: return false
        return try {
            videoCapturer = capturer
            val source = factoryNow.createVideoSource(capturer.isScreencast)
            videoSource = source
            val helper = SurfaceTextureHelper.create("pulse-group-video", eglBaseContext)
            videoTextureHelper = helper
            capturer.initialize(helper, context, source.capturerObserver)
            val startedEnhanced = if (enhanced) {
                try {
                    capturer.startCapture(CallVideoBoost.WIDTH, CallVideoBoost.HEIGHT, CallVideoBoost.FPS)
                    true
                } catch (_: Exception) {
                    runCatching { capturer.stopCapture() }
                    false
                }
            } else false
            if (!startedEnhanced) {
                capturer.startCapture(CallVideoPolicy.VIDEO_WIDTH, CallVideoPolicy.VIDEO_HEIGHT, CallVideoPolicy.VIDEO_FPS)
            }
            val track = factoryNow.createVideoTrack("pulse-group-video0", source)
            localVideoTrackRef = track
            track.setEnabled(true)
            _localVideoTrack.value = track
            if (startedEnhanced && proof != null) {
                boostingVideo = true
                val ticket = generation
                videoBoostTask = videoBoost.observe(scope, proof,
                    stillOwned = { videoCapturer === capturer && ownsCall(ticket) },
                    withinGroupBudget = { peers.size <= 2 && _snapshot.value.members.size <= 3 },
                    videoPeers = { peers.values.toList() }, downshift = { downshiftVideoBoost(capturer) })
            }
            true
        } catch (e: Throwable) {
            Log.e(TAG, "camera attach failed", e)
            releaseVideo()
            false
        }
    }

    private fun downshiftVideoBoost(capturer: CameraVideoCapturer, restart: Boolean = true) {
        if (!boostingVideo || videoCapturer !== capturer) return
        boostingVideo = false
        restoreVideoCaps.values.forEach { it() }
        restoreVideoCaps.clear()
        runCatching { videoSource?.adaptOutputFormat(CallVideoPolicy.VIDEO_WIDTH, CallVideoPolicy.VIDEO_HEIGHT, CallVideoPolicy.VIDEO_FPS) }
        if (restart) runCatching { capturer.changeCaptureFormat(CallVideoPolicy.VIDEO_WIDTH, CallVideoPolicy.VIDEO_HEIGHT, CallVideoPolicy.VIDEO_FPS) }
    }

    private fun closePeer(peerId: String) {
        voiceQualityTasks.remove(peerId)?.cancel()
        restoreVideoCaps.remove(peerId)
        peerObservers.remove(peerId)
        peers.remove(peerId)?.let { pc ->
            runCatching { pc.close() }
            runCatching { pc.dispose() }
        }
        peerRemoteDescSet.remove(peerId)
        pendingIce.remove(peerId)
        pendingLocalIce.remove(peerId)
        localSdpSent.remove(peerId)
        negotiating.remove(peerId)
        _remoteVideoTracks.value = _remoteVideoTracks.value - peerId
    }

    private fun releaseVideo() {
        videoBoostTask?.cancel()
        videoBoostTask = null
        boostingVideo = false
        restoreVideoCaps.clear()
        runCatching { videoCapturer?.stopCapture() }
        runCatching { videoCapturer?.dispose() }
        videoCapturer = null
        runCatching { localVideoTrackRef?.dispose() }
        localVideoTrackRef = null
        _localVideoTrack.value = null
        runCatching { videoSource?.dispose() }
        videoSource = null
        runCatching { videoTextureHelper?.dispose() }
        videoTextureHelper = null
    }

    /** Invalidate first; each native release is independent so one failure cannot retain the mic. */
    private fun teardownMedia() {
        joinAttemptId = null
        expectedJoin = null
        generation++
        probeRevision++
        joinTask?.cancel()
        ringTask?.cancel()
        joinTask = null
        ringTask = null
        peerObservers.clear()
        peers.keys.toList().forEach(::closePeer)
        peerRemoteDescSet.clear()
        pendingIce.clear()
        pendingLocalIce.clear()
        localSdpSent.clear()
        negotiating.clear()
        _remoteVideoTracks.value = emptyMap()
        releaseVideo()
        runCatching { localAudioTrack?.setEnabled(false) }
        runCatching { localAudioTrack?.dispose() }
        localAudioTrack = null
        runCatching { localAudioSource?.dispose() }
        localAudioSource = null
        runCatching { factory?.dispose() }
        factory = null
        runCatching { adm?.release() }
        adm = null
        joinedConvId = null
        joinedAtMs = 0
        joinSentAtMs = 0
        joinIntent = false
        ringAfterAdmission = false
        currentCallId = ""
        callRepository = null
        runCatching { audio.release() }
        if (ownsForegroundService) {
            ownsForegroundService = false
            runCatching { CallForegroundService.stop(context) }
        }
        _snapshot.value = _snapshot.value.copy(members = emptyList(), durationSec = 0,
            micEnabled = true, cameraEnabled = true)
    }

    private suspend fun emitSignal(signal: GroupCallSignalOut) {
        check(ownsCall(generation) && relayConnected) { "Group call is no longer connected" }
        checkNotNull(callRepository).emitGroupCall(signal)
    }

    // peer observer (per remote member)

    private inner class GroupPeerObserver(
        private val peerId: String,
        private val conversationId: String,
        private val ticket: Long,
    ) : PeerConnection.Observer {
        private fun current(): Boolean = ownsCall(ticket) && peerObservers[peerId] === this
        private fun onCurrent(action: () -> Unit) { main.post { if (current()) action() } }
        override fun onIceCandidate(candidate: IceCandidate) {
            onCurrent {
                val signal = GroupCallSignalOut(event = GroupCallEvents.ICE, conversationId = conversationId,
                    callId = currentCallId, from = meId, to = peerId, kind = kind, candidate = candidate.sdp,
                    sdpMid = candidate.sdpMid, sdpMLineIndex = candidate.sdpMLineIndex)
                if (peerId !in localSdpSent) {
                    val queued = pendingLocalIce.getOrPut(peerId) { mutableListOf() }
                    if (queued.size < 256) queued.add(signal)
                } else scope.launch {
                    if (!current()) return@launch
                    try { emitSignal(signal) } catch (cancelled: CancellationException) { throw cancelled } catch (_: Exception) { if (current()) onTransportLost() }
                }
            }
        }

        override fun onIceCandidatesRemoved(candidates: Array<out IceCandidate>) = Unit
        override fun onIceConnectionChange(state: PeerConnection.IceConnectionState) = Unit
        override fun onConnectionChange(newState: PeerConnection.PeerConnectionState) {
            if (newState == PeerConnection.PeerConnectionState.FAILED || newState == PeerConnection.PeerConnectionState.CLOSED) {
                onCurrent { closePeer(peerId) }
            }
        }
        override fun onSignalingChange(state: PeerConnection.SignalingState) = Unit
        override fun onIceConnectionReceivingChange(receiving: Boolean) = Unit
        override fun onIceGatheringChange(state: PeerConnection.IceGatheringState) = Unit
        override fun onAddStream(stream: org.webrtc.MediaStream) = Unit
        override fun onRemoveStream(stream: org.webrtc.MediaStream) {
            // Peer gone - drop their tile's video source.
            onCurrent { _remoteVideoTracks.value = _remoteVideoTracks.value - peerId }
        }
        override fun onDataChannel(channel: org.webrtc.DataChannel) = Unit
        override fun onRenegotiationNeeded() = Unit

        /** UNIFIED_PLAN remote video intake - audio goes through the ADM path. */
        override fun onTrack(transceiver: org.webrtc.RtpTransceiver) {
            val track = transceiver.receiver?.track() as? VideoTrack ?: return
            onCurrent { _remoteVideoTracks.value = _remoteVideoTracks.value + (peerId to track) }
        }
    }

    private data class IceCandidateWire(val candidate: String, val sdpMid: String?, val sdpMLineIndex: Int)

    private companion object {
        const val TAG = "GroupCallEngine"
        const val PROBE_INTERVAL_MS = 20_000L
    }
}
