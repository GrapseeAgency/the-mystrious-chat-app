import Combine
import Foundation

// Pulse - W5-f session-scoped voice rooms owner (voice + stage +
// space). Created by PulseSession.startVoiceRooms(viewer:) at
// identity adoption (mirrors startStories), so room MEMBERSHIP
// SURVIVES surface close (VR-1) - the ChatRoomView pill + the
// fullScreenCover host both read this one instance.
//
// Consumes the 7 rooms signals via session.signals (they keep
// flowing to other subscribers unchanged) and emits through
// session.emitRoomSignal (payloads from the pure VoiceRoomWire
// builders, unit-tested against the relay's validation).

@MainActor
public final class VoiceRoomSessionModel: ObservableObject {
    public enum Surface: Equatable, Sendable {
        case voice, stage, space
    }

    /// One caption strip row (ephemeral - never stored, VR-7/spec §1.4).
    public struct Caption: Equatable, Identifiable, Sendable {
        public let id: UUID
        public let userId: String
        public let name: String
        public let color: String?
        public let text: String
        /// Received-at stamp for the 7 s TTL sweep.
        public let at: Date
    }

    // published state (three pure machines + UI bits)
    @Published public private(set) var voice = VoiceRoomModel()
    @Published public private(set) var stage: StageModel
    @Published public private(set) var stageEndPending = false
    private var stageEndWait: Task<Void, Never>?
    @Published public private(set) var space: SpaceModel
    @Published public private(set) var captions: [Caption] = []
    /// The open surface (nil = closed; the pill shows while joined).
    @Published public private(set) var surface: Surface?
    /// VR-7 - captions toggle, persisted (PulsePrefs.voiceCaptionsKey).
    @Published public private(set) var captionsEnabled: Bool
    @Published private(set) var captionPermissionChanged = false
    private let captioner = PulseDeviceRoomCaptioner()
    private var captionTask: Task<Void, Never>?
    private var captionRun = UUID()

    var canGenerateRoomCaptions: Bool {
        !session.roomCaptionsUseDeviceRecognition || (captioner.supported && captioner.authorized)
    }
    var canAskForDeviceCaptions: Bool {
        session.roomCaptionsUseDeviceRecognition && captioner.supported && captioner.permissionUndetermined
    }

    /// VR-10 - honest mic issue banner (denied / busy / absent); the
    /// room still joins and listens.
    @Published public private(set) var micIssue: String?
    @Published public private(set) var microphoneReady = false
    @Published public private(set) var audioIssue: String?
    @Published public private(set) var liveRoomIssue: String?
    @Published public private(set) var requestingMicrophone = false

    public static let captionTtlMs: Double = 7000
    public static let captionKeep = 3
    /// Client-side spacing between caption emits (server enforces 700 ms).
    public static let transcriptSpacingMs: Double = 700

    private unowned let session: PulseSession
    private let ownerEpoch: UUID
    private let ownerId: String
    private let ownerGateway: URL
    private var ownsSession: Bool {
        session.sessionGeneration == ownerEpoch && session.viewer?.id == ownerId &&
            session.api.baseURL == ownerGateway && !ownerId.isEmpty
    }
    private var cancellables: Set<AnyCancellable> = []
    private let engine: any VoiceRoomAudioDriving
    private var audioGeneration = UUID()
    private var captionGeneration = UUID()
    private var microphoneRequestGeneration = UUID()
    private(set) var audioJoinTask: Task<Void, Never>?
    private var accumulator = CaptionWindowAccumulator()
    private var lastTranscriptEmitMs: Double = 0
    /// The caption toggle store (the ONLY persisted artefact of the
    /// rooms feature - spec §1.4). Key shared with PulsePrefs.
    private let defaults: UserDefaults

    public convenience init(session: PulseSession, defaults: UserDefaults = .standard) {
        self.init(session: session, defaults: defaults, engine: VoiceRoomAudioEngine())
    }

    init(session: PulseSession, defaults: UserDefaults, engine: any VoiceRoomAudioDriving) {
        self.engine = engine
        self.session = session
        self.defaults = defaults
        let myId = session.viewer?.id ?? ""
        ownerId = myId
        ownerEpoch = session.sessionGeneration
        ownerGateway = session.api.baseURL
        stage = StageModel(myId: myId)
        space = SpaceModel(myId: myId)
        captionsEnabled = defaults.bool(forKey: PulsePrefs.voiceCaptionsKey)

        installAudioCallbacks()

        // 1 s caption TTL sweep (VR-7; PulseSession pruneTypers pattern).
        Timer.publish(every: 1, on: .main, in: .common)
            .autoconnect()
            .receive(on: DispatchQueue.main)
            .sink { [weak self] _ in self?.sweepCaptions() }
            .store(in: &cancellables)
        // Rooms signals are NOT self-subscribed: PulseSession.handle routes
        // the 7 rooms events + connectionState here (single delivery).
    }

    private func installAudioCallbacks() {
        let generation = audioGeneration
        // R56 (section 7, item 11): the OS took the audio session (phone
        // call, Siri, alarm) - the room leaves honestly and never silently
        // resumes (Android focus-loss parity). The wrapper only owns the
        // session while a room is joined, and that flag gates the handler.
        engine.onInterruption = { [weak self] in
            DispatchQueue.main.async {
                guard let self, self.ownsSession, self.audioGeneration == generation,
                      self.engine.isSessionActive else { return }
                self.leaveVoice()
                self.audioIssue = "Audio was interrupted by another app. Rejoin when ready."
            }
        }
        // Engine callbacks fire on the audio tap thread - hop to the main
        // queue (strict FIFO keeps chunk ORDER intact; Task would not).
        engine.onChunk = { [weak self] chunk in
            DispatchQueue.main.async {
                guard let self, self.ownsSession, self.audioGeneration == generation else { return }
                self.handleLocalChunk(chunk)
            }
        }
        engine.onSamples = { [weak self] samples in
            DispatchQueue.main.async {
                guard let self, self.ownsSession, self.audioGeneration == generation else { return }
                self.handleCapturedSamples(samples)
            }
        }
        engine.onError = { [weak self] text in
            DispatchQueue.main.async {
                guard let self, self.ownsSession, self.audioGeneration == generation else { return }
                self.micIssue = text
            }
        }

    }

    private func invalidateAudioAttempt() {
        audioGeneration = UUID()
        cancelPendingMicrophoneRequest()
        accumulator.clear()
        cancelCaptionGeneration()
        audioJoinTask?.cancel()
        audioJoinTask = nil
    }

    func cancelPendingMicrophoneRequest() {
        microphoneRequestGeneration = UUID()
        requestingMicrophone = false
    }

    // viewer helpers

    private var viewerId: String { session.viewer?.id ?? "" }
    private var viewerName: String { session.viewer?.name ?? "Someone" }
    private var viewerUsername: String? { session.viewer?.username }
    private var viewerColor: String? { session.viewer?.color }

    private func nowMs() -> Double {
        ProcessInfo.processInfo.systemUptime * 1000
    }

    // signal routing

    /// Routed from PulseSession.handle - the 7 rooms signals AND
    /// connectionState land here exactly once.
    func handle(_ signal: PulseSocketClient.Signal) {
        guard ownsSession else { return }
        switch signal {
        case .voiceRoster(let conversationId, let rawPeers):
            handleVoiceRoster(conversationId: conversationId, rawPeers: rawPeers)
        case .voicePtt(let conversationId, let userId, let active):
            guard conversationId == voice.conversationId else { return }
            voice.applyPtt(userId: userId, on: active)
        case .voiceChunk(let conversationId, let userId, let seq, let data):
            handleVoiceChunk(conversationId: conversationId, userId: userId, seq: seq, data: data)
        case .voiceTranscript(let roomId, let speakerId, let text):
            guard roomId == voice.conversationId else { return }
            let peer = voice.roster.first { $0.id == speakerId }
            appendCaption(userId: speakerId, name: peer?.name ?? "Someone", color: peer?.color, text: text)
        case .stageState(let conversationId, let raw):
            guard conversationId == stage.conversationId else { return }
            if let state = Self.decode(WireStageState.self, from: raw) {
                let previouslyAllowed = stage.canSpeak
                let previousHost = stage.state?.host
                stage.apply(state: state)
                if previousHost?.id != state.host?.id || previousHost?.moderationProof != state.host?.moderationProof {
                    clearStageEnd()
                }
                if previouslyAllowed && !stage.canSpeak {
                    invalidateAudioAttempt()
                    requestingMicrophone = false
                    accumulator.clear()
                    installAudioCallbacks()
                }
                if !stage.canSpeak {
                    if voice.transmitting { stopTransmitting(emitPttOff: true) }
                    if microphoneReady {
                        microphoneReady = false
                        audioIssue = engine.stopMicrophone()
                        voice.playback = [:]
                    }
                }
                if stage.consumeVoiceSeatRequest() { emitVoiceJoin(conversationId: conversationId) }
            }
        case .stageEnded(let conversationId):
            guard conversationId == stage.conversationId else { return }
            finishStageTeardown(toast: "The stage ended")
        case .spaceState(let conversationId, let raw):
            guard space.joined, conversationId == spaceConversationId else { return }
            if let state = Self.decode(WireSpaceState.self, from: raw) {
                let verdict = space.apply(state: state, nowMs: nowMs())
                // R1-W2G D46 - an adopted SERVER position is the last known
                // position too; the cache refreshes with the server's truth.
                if case .adopt(let x, let y) = verdict {
                    storeLastPosition(roomId: conversationId, x: x, y: y)
                }
            }
        case .connectionState(let isOn):
            handleConnection(connected: isOn)
        default:
            break
        }
    }

    private static func decode<T: Decodable>(_ type: T.Type, from raw: [String: Any]) -> T? {
        guard JSONSerialization.isValidJSONObject(raw),
              let data = try? JSONSerialization.data(withJSONObject: raw) else { return nil }
        return try? JSONDecoder().decode(T.self, from: data)
    }

    // voice room (VR-1…VR-11)

    public func joinVoice(conversationId: String) {
        guard ownsSession, !conversationId.isEmpty else { return }
        if session.roomCaptionsUseDeviceRecognition, space.joined, spaceConversationId != conversationId {
            liveRoomIssue = "Leave the current space before joining a different live room."
            return
        }
        if voice.status == .joined, voice.conversationId == conversationId {
            voice.userJoinedVoice = true
            open(.voice)
            return
        }
        guard voice.status == .idle || voice.status == .error else { return }
        liveRoomIssue = nil
        voice.beginJoin(conversationId: conversationId)
        open(.voice)
        invalidateAudioAttempt()
        if session.roomCaptionsUseDeviceRecognition {
            // Joining is a listen-only admission. Opening the microphone is
            // a different explicit control and still does not start PTT.
            microphoneReady = false; micIssue = nil
            installAudioCallbacks()
            emitVoiceJoin()
            return
        }
        let ticket = audioGeneration
        let epoch = session.sessionGeneration
        audioJoinTask = Task { [weak self] in
            guard !Task.isCancelled, let self else { return }
            let granted = await engine.requestMicPermission()
            guard !Task.isCancelled, audioGeneration == ticket,
                  session.sessionGeneration == epoch,
                  voice.conversationId == conversationId, voice.status == .joining else { return }
            activateAudioAndJoin(granted: granted)
        }
    }

    /// Permission → session → engine → optimistic join + emit.
    private func activateAudioAndJoin(granted: Bool) {
        installAudioCallbacks()
        micIssue = engine.startCapture(micGranted: granted)
        microphoneReady = micIssue == nil
        audioIssue = microphoneReady ? nil : engine.startPlayback()
        engine.resetChunker()
        voice.markJoined()
        emitVoiceJoin()
    }

    public func leaveVoice() {
        invalidateAudioAttempt()
        guard voice.status != .idle else { return }
        // A shared stage seat keeps listening, but relinquishes microphone consent.
        if stage.joined, stage.conversationId == voice.conversationId {
            stopTransmitting(emitPttOff: voice.transmitting)
            voice.userJoinedVoice = false
            microphoneReady = false
            audioIssue = engine.stopMicrophone()
            installAudioCallbacks()
            return
        }
        stopTransmitting(emitPttOff: voice.transmitting)
        emitVoiceLeave()
        voice.leave()
        engine.stopCapture()
        microphoneReady = false
        audioIssue = nil
        micIssue = nil
        captions = []
        accumulator.clear()
    }

    /// VR-3 - PTT hold/latch share this gate: disabled when muted,
    /// not joined, disconnected or mic-denied (honest, never fake).
    public var mayUseMicrophone: Bool {
        guard ownsSession, voice.status == .joined else { return false }
        if session.roomCaptionsUseDeviceRecognition && (!session.isForeground || !voice.connected) { return false }
        if stage.joined, stage.conversationId == voice.conversationId { return stage.canSpeak }
        return voice.userJoinedVoice
    }

    public var canTransmit: Bool {
        (surface == .voice || surface == .stage) && surfaceConversationId == voice.conversationId
            && mayUseMicrophone && microphoneReady && audioIssue == nil
            && voice.status == .joined
            && !voice.micMuted
            && voice.connected
            && micIssue == nil
    }

    public func setPtt(on: Bool) {
        guard voice.status == .joined else { return }
        if on {
            guard canTransmit, !voice.transmitting, !stageEndPending else { return }
            liveRoomIssue = nil
            voice.transmitting = true
            engine.setGate(transmitting: true, muted: voice.micMuted)
            if captionsEnabled && canGenerateRoomCaptions {
                accumulator.setEnabled(true)
            }
            emitVoicePtt(on: true)
        } else {
            guard voice.transmitting else { return }
            stopTransmitting(emitPttOff: true)
        }
    }

    /// Release path: gate OFF first (no further samples), then the
    /// proportional partial flush + caption tail (VR-4/VR-7).
    func nativeRoomUnavailable(_ room: String) {
        guard ownsSession, room == surfaceConversationId || room == voice.conversationId || room == spaceConversationId else { return }
        let onDisplay = surface
        let message = "Couldn't verify this live room. Try joining again."
        if stage.conversationId == room { leaveStage() }
        if voice.conversationId == room { leaveVoice() }
        if spaceConversationId == room { leaveSpace() }
        surface = onDisplay
        surfaceConversationId = onDisplay == nil ? nil : room
        liveRoomIssue = message
        if onDisplay == .voice { voice.fail(message) }
        if onDisplay == .space { space.fail(message) }
    }

    func rejectNativeTransmit(room: String) {
        guard ownsSession, voice.conversationId == room else { return }
        if voice.transmitting { stopTransmitting(emitPttOff: true) }
        liveRoomIssue = "Talking wasn't confirmed. Release and press again when connected."
    }

    private func stopTransmitting(emitPttOff: Bool) {
        voice.transmitting = false
        engine.setGate(transmitting: false, muted: voice.micMuted)
        engine.flushPartial()
        if let tail = accumulator.takeTail() {
            startTranscription(window: tail)
        }
        accumulator.setEnabled(false)
        if emitPttOff {
            emitVoicePtt(on: false)
        }
    }

    /// VR-6 - software gate is the truth; muting while transmitting
    /// force-stops the PTT (the model reports the force-stop).
    public func setMicMuted(_ muted: Bool) {
        let forceStopped = voice.setMicMuted(muted)
        if forceStopped {
            engine.setGate(transmitting: false, muted: true)
            engine.flushPartial()
            if let tail = accumulator.takeTail() {
                startTranscription(window: tail)
            }
            accumulator.setEnabled(false)
            emitVoicePtt(on: false)
        } else {
            engine.setGate(transmitting: voice.transmitting, muted: muted)
        }
    }

    public func setCaptions(_ enabled: Bool) {
        if enabled != captionsEnabled { cancelCaptionGeneration() }
        captionsEnabled = enabled
        defaults.set(enabled, forKey: PulsePrefs.voiceCaptionsKey)
        if enabled && canAskForDeviceCaptions { grantDeviceCaptionsFromToggle() }
        if !enabled { accumulator.clear() }
    }

    func grantDeviceCaptionsFromToggle() {
        guard captionsEnabled, canAskForDeviceCaptions else { return }
        let epoch = session.sessionGeneration
        captioner.authorizeFromToggle { [weak self] _ in
            guard let self, self.session.sessionGeneration == epoch else { return }
            self.captionPermissionChanged.toggle()
            // The permission callback never starts capture or opens a PTT gate.
        }
    }

    private func cancelCaptionGeneration() {
        captionGeneration = UUID(); captionRun = UUID()
        captionTask?.cancel(); captionTask = nil
        captioner.cancel()
    }

    /// VR-10 - the mic banner's "Try again": re-run permission + engine
    /// start; the room stays joined and listening throughout.
    public func retryMicAccess() async {
        guard mayUseMicrophone, !requestingMicrophone, let conversationId = voice.conversationId,
              surface == .voice || surface == .stage, surfaceConversationId == conversationId else { return }
        requestingMicrophone = true
        let ticket = audioGeneration
        let request = microphoneRequestGeneration
        defer { if microphoneRequestGeneration == request { requestingMicrophone = false } }
        let epoch = session.sessionGeneration
        let granted = await engine.requestMicPermission()
        guard !Task.isCancelled, audioGeneration == ticket, microphoneRequestGeneration == request,
              session.sessionGeneration == epoch,
              mayUseMicrophone, voice.conversationId == conversationId else { return }
        micIssue = engine.startCapture(micGranted: granted)
        microphoneReady = micIssue == nil
        audioIssue = microphoneReady ? nil : engine.startPlayback()
    }

    private func handleVoiceRoster(conversationId: String, rawPeers: [[String: Any]]) {
        guard conversationId == voice.conversationId else { return }
        guard let roster = WireVoiceRoster.decode(conversationId: conversationId, rawPeers: rawPeers) else { return }
        let liveIds = Set((roster.peers ?? []).map(\.id))
        for peer in voice.roster where !liveIds.contains(peer.id) { engine.resetPeer(peer.id) }
        voice.applyRoster(roster)

        let containsMe = (roster.peers ?? []).contains { $0.id == viewerId }
        if session.roomCaptionsUseDeviceRecognition, containsMe {
            liveRoomIssue = nil
            if !engine.isSessionActive { audioIssue = engine.startPlayback() }
        }
        guard !containsMe else { return }
        // VR-8 - joined but absent: rate-limited re-join (2 s).
        let now = nowMs()
        guard voice.mayResync(nowMs: now) else { return }
        voice.noteResync(nowMs: now)
        // FIX #3 seam - stage-joined but the voice roster dropped me
        // (forced removal): re-arm the seat, then re-join so I keep HEARING.
        stage.markVoiceSeatRemoved()
        emitVoiceJoin()
        stage.consumeVoiceSeatRequest()
    }

    private func handleVoiceChunk(conversationId: String, userId: String, seq: Int, data: String) {
        guard ownsSession, voice.connected, conversationId == voice.conversationId, userId != viewerId,
              voice.roster.contains(where: { $0.id == userId }) else { return }
        guard let samples = VoiceRoomAudioEngine.decode(base64: data), !samples.isEmpty else {
            return // corrupt chunk dropped silently (VR-5)
        }
        let now = nowMs()
        let durationMs = Double(samples.count) / (VoiceRoomAudioEngine.sampleRate / 1000.0)
        guard case .schedule(let atMs) = voice.decide(
            seq: seq,
            userId: userId,
            nowMs: now,
            chunkDurationMs: durationMs,
        ) else { return }
        engine.play(userId: userId, base64: data, atMs: atMs, nowMs: now)
    }

    private func handleLocalChunk(_ chunk: VoicePcmChunkOut) {
        guard ownsSession, voice.connected, mayUseMicrophone, microphoneReady, let conversationId = voice.conversationId else { return }
        emitRoom(.voiceChunk, VoiceRoomWire.voiceChunk(
            conversationId: conversationId,
            userId: viewerId,
            seq: chunk.seq,
            data: chunk.base64,
        ))
    }

    private func handleCapturedSamples(_ samples: [Int16]) {
        guard voice.transmitting, captionsEnabled, canGenerateRoomCaptions else { return }
        if let window = accumulator.feed(samples) {
            startTranscription(window: window)
        }
    }

    // captions pipeline (VR-7)

    private func startTranscription(window: [Int16]) {
        guard captionTask == nil, let conversationId = voice.conversationId, let store = session.store, !window.isEmpty,
              canGenerateRoomCaptions, captionsEnabled else {
            if captionTask == nil { accumulator.endFlush() }
            return
        }
        let local = session.roomCaptionsUseDeviceRecognition
        let requesterId = viewerId, captionTicket = captionGeneration, ticket = audioGeneration
        let epoch = session.sessionGeneration, api = session.api
        let run = UUID()
        captionRun = run
        captionTask = Task { @MainActor [weak self, weak store] in
            guard let self else { return }
            defer {
                if self.captionRun == run {
                    self.captionTask = nil
                    self.accumulator.endFlush()
                }
            }
            guard let store else { return }
            @MainActor func current() -> Bool {
                !Task.isCancelled && self.audioGeneration == ticket && self.captionGeneration == captionTicket &&
                    self.voice.conversationId == conversationId && self.voice.connected && self.captionsEnabled &&
                    self.session.ownsSignedRoomRead(api, generation: epoch, store: store) &&
                    self.session.roomCaptionsUseDeviceRecognition == local && self.session.isForeground
            }
            guard current() else { return }
            let transcript: String?
            if local {
                transcript = await self.captioner.transcribe(window)
            } else {
                let wav = WavEncoder.base64Wav(samples: window)
                transcript = (try? await api.transcribeVoice(conversationId: conversationId,
                    requesterId: requesterId, audioBase64: wav))?.transcript
            }
            guard current(), let transcript else { return }
            var text = ""
            for scalar in transcript.trimmingCharacters(in: .whitespacesAndNewlines).unicodeScalars.prefix(280) {
                text.unicodeScalars.append(scalar)
            }
            guard !text.isEmpty else { return }
            let now = self.nowMs()
            guard now - self.lastTranscriptEmitMs >= Self.transcriptSpacingMs else { return }
            self.lastTranscriptEmitMs = now
            self.emitRoom(.voiceTranscript, VoiceRoomWire.voiceTranscript(conversationId: conversationId,
                userId: requesterId, text: text))
        }
    }

    private func appendCaption(userId: String, name: String, color: String?, text: String) {
        guard !text.isEmpty else { return }
        captions.append(Caption(id: UUID(), userId: userId, name: name, color: color, text: text, at: Date()))
        if captions.count > Self.captionKeep {
            captions.removeFirst(captions.count - Self.captionKeep)
        }
    }

    private func sweepCaptions() {
        let cutoff = Date().addingTimeInterval(-Self.captionTtlMs / 1000.0)
        captions.removeAll { $0.at < cutoff }
    }

    public func retryPlayback() {
        guard voice.status == .joined else { return }
        audioIssue = engine.startPlayback()
    }

    // stage (ST-1…ST-8)

    public func joinStage(conversationId: String) {
        guard ownsSession, !conversationId.isEmpty, !stage.joined else { return }
        if session.roomCaptionsUseDeviceRecognition, space.joined, spaceConversationId != conversationId {
            liveRoomIssue = "Leave the current space before joining a different stage."
            return
        }
        liveRoomIssue = nil
        guard voice.conversationId == nil || voice.conversationId == conversationId else {
            session.toasts.show("Leave your other voice room before joining this stage.")
            return
        }
        // A stage listener owns a real playback seat without microphone permission.
        if voice.status == .idle || voice.status == .error {
            invalidateAudioAttempt()
            voice.beginJoin(conversationId: conversationId, userInitiated: false)
            microphoneReady = false
            micIssue = nil
            installAudioCallbacks()
            audioIssue = engine.startPlayback()
            if !session.roomCaptionsUseDeviceRecognition { voice.markJoined() }
        }
        if voice.status == .joining && !session.roomCaptionsUseDeviceRecognition {
            invalidateAudioAttempt()
            installAudioCallbacks()
            voice.markJoined()
            audioIssue = engine.startPlayback()
        }
        invalidateAudioAttempt()
        requestingMicrophone = false
        accumulator.clear()
        installAudioCallbacks()
        if voice.transmitting { stopTransmitting(emitPttOff: true) }
        if microphoneReady {
            microphoneReady = false
            audioIssue = engine.stopMicrophone()
        }
        if session.roomCaptionsUseDeviceRecognition {
            for peer in voice.roster { engine.resetPeer(peer.id) }
            voice.playback = [:]
            captions = []
        }
        stage.beginJoin(conversationId: conversationId, asHost: false)
        open(.stage)
        emitStageJoin(asHost: false) // ST-1 - ALWAYS as listener
        // FIX #3 - every joined role holds a voice seat (audience hears).
        if stage.consumeVoiceSeatRequest() {
            emitVoiceJoin(conversationId: conversationId)
        }
    }

    public func leaveStage() {
        guard stage.joined, let conversationId = stage.conversationId else { return }
        clearStageEnd()
        emitRoom(.stageLeave, VoiceRoomWire.stageLeave(conversationId: conversationId))
        let seatConversationId = conversationId
        revokeStageMicrophone()
        stage.leave()
        if voice.conversationId == seatConversationId {
            if voice.userJoinedVoice {
                if session.roomCaptionsUseDeviceRecognition { emitVoiceJoin(conversationId: seatConversationId) }
            } else {
                releaseVoiceSeat()
            }
        }
    }

    public func setHandRaised(_ raised: Bool) {
        guard stage.joined, let conversationId = stage.conversationId else { return }
        if raised {
            guard stage.canRaiseHand else { return } // listener-only (ST-3)
        }
        stage.setHandRaised(raised)
        emitRoom(.stageHand, VoiceRoomWire.stageHand(conversationId: conversationId, userId: viewerId, raised: raised))
    }

    public func approveHand(_ reviewed: WireStagePerson) {
        moderateStage(reviewed, approve: true)
    }

    public func muteMember(_ reviewed: WireStagePerson) {
        moderateStage(reviewed, approve: false)
    }

    private func moderateStage(_ reviewed: WireStagePerson, approve: Bool) {
        guard stage.isHost, let conversationId = stage.conversationId, let snapshot = stage.state else { return }
        let candidates = approve ? snapshot.handList : snapshot.handList + snapshot.speakerList
        guard candidates.contains(where: {
            $0.id == reviewed.id && $0.moderationProof == reviewed.moderationProof
        }) else { return }
        var payload = approve
            ? VoiceRoomWire.stageApprove(conversationId: conversationId, byUserId: viewerId, targetUserId: reviewed.id)
            : VoiceRoomWire.stageMute(conversationId: conversationId, byUserId: viewerId, targetUserId: reviewed.id)
        if let proof = reviewed.moderationProof { payload["moderationProof"] = proof }
        emitRoom(approve ? .stageApprove : .stageMute, payload)
    }

    /// The second tap requests an end. Feed confirmation owns teardown.
    public func endStage(reviewedHost: WireStagePerson) {
        guard ownsSession, stage.canEnd, !stageEndPending, let conversationId = stage.conversationId,
              let current = stage.state?.host, current.id == reviewedHost.id,
              current.moderationProof == reviewedHost.moderationProof else { return }
        revokeStageMicrophone()
        stageEndPending = true
        stageEndWait = Task { [weak self] in
            do { try await Task.sleep(nanoseconds: 8_000_000_000) } catch { return }
            guard let self, self.ownsSession, self.stage.conversationId == conversationId,
                  self.stageEndPending else { return }
            self.stageChangeUnconfirmed(room: conversationId, ending: true)
        }
        var payload = VoiceRoomWire.stageEnd(conversationId: conversationId, byUserId: viewerId)
        if let proof = reviewedHost.moderationProof { payload["moderationProof"] = proof }
        emitRoom(.stageEnd, payload)
    }

    func stageChangeUnconfirmed(room: String, ending: Bool, claiming: Bool = false) {
        guard ownsSession, stage.conversationId == room, stage.isHost || claiming else { return }
        if ending { clearStageEnd() }
        session.toasts.show(ending ? "Ending wasn't confirmed. Review the current stage."
            : claiming ? "The host seat wasn't confirmed. Review the current stage."
            : "Stage change not confirmed. Review the current roster before trying again.")
    }

    private func clearStageEnd() {
        stageEndWait?.cancel()
        stageEndWait = nil
        stageEndPending = false
    }

    /// Host claim is separate from restoring attendance in a native stage.
    public func claimHost(review: String?) {
        guard ownsSession, stage.canClaimHost, let conversationId = stage.conversationId,
              stage.state?.hostReview == review else { return }
        if session.roomCaptionsUseDeviceRecognition {
            guard let review else { stageChangeUnconfirmed(room: conversationId, ending: false, claiming: true); return }
            session.emitRoomSignal(event: "stage:claim", payload: ["conversationId": conversationId, "hostReview": review])
        } else {
            emitStageJoin(asHost: true)
        }
    }

    private func emitStageJoin(asHost: Bool, restore: Bool = false) {
        guard let conversationId = stage.conversationId else { return }
        let native = session.roomCaptionsUseDeviceRecognition
        var payload = VoiceRoomWire.stageJoin(conversationId: conversationId, userId: viewerId, name: viewerName,
            username: viewerUsername, color: viewerColor, asHost: native ? false : asHost)
        if native && restore { payload["restore"] = true }
        emitRoom(.stageJoin, payload)
    }

    /// stage:ended - full local teardown + surface close + toast (ST-5).
    private func revokeStageMicrophone() {
        cancelPendingMicrophoneRequest()
        stopTransmitting(emitPttOff: voice.transmitting)
        captionGeneration = UUID()
        accumulator.clear()
        if session.roomCaptionsUseDeviceRecognition {
            for peer in voice.roster { engine.resetPeer(peer.id) }
            voice.playback = [:]
            captions = []
        }
        if microphoneReady {
            microphoneReady = false
            audioIssue = engine.stopMicrophone()
        }
    }

    func nativeStageAttendanceUnavailable(_ room: String) {
        guard ownsSession, stage.joined, stage.conversationId == room else { return }
        clearStageEnd()
        revokeStageMicrophone()
        stage.leave()
        if voice.conversationId == room {
            if voice.userJoinedVoice { emitVoiceJoin(conversationId: room) }
            else { releaseVoiceSeat(sendRemote: false) }
        }
        liveRoomIssue = "Your Stage connection ended. Join it again to listen."
    }

    private func finishStageTeardown(toast: String) {
        clearStageEnd()
        let seatConversationId = stage.conversationId
        revokeStageMicrophone()
        stage.applyEnded()
        if surface == .stage { surface = nil; surfaceConversationId = nil }
        session.toasts.show(toast)
        if let seatConversationId, voice.conversationId == seatConversationId {
            if voice.userJoinedVoice {
                if session.roomCaptionsUseDeviceRecognition { emitVoiceJoin(conversationId: seatConversationId) }
            } else {
                releaseVoiceSeat()
            }
        }
    }

    // space (SP-1…SP-5)

    public func joinSpace(conversationId: String) {
        guard ownsSession, !conversationId.isEmpty else { return }
        if session.roomCaptionsUseDeviceRecognition, let room = voice.conversationId,
           room != conversationId, voice.status == .joined || voice.status == .joining {
            liveRoomIssue = "Leave the current voice room before joining a different space."
            return
        }
        if space.joined, spaceConversationId == conversationId { open(.space); return }
        liveRoomIssue = nil
        if space.joined { leaveSpace() }
        spaceGeneration = UUID()
        space.beginJoin()
        // R1-W2G D46 - the durable last-position cache seeds the initial
        // target on rejoin (web falls back to 0.5/0.5); the server still
        // wins when its state returns a real self position (apply()).
        if let cached = loadLastPosition(roomId: conversationId) {
            space.seedInitialPosition(x: cached.x, y: cached.y)
        }
        spaceConversationId = conversationId
        open(.space)
        emitRoom(.spaceJoin, VoiceRoomWire.spaceJoin(
            conversationId: conversationId,
            userId: viewerId,
            name: viewerName,
            username: viewerUsername,
            color: viewerColor,
        ))
    }

    public func leaveSpace() {
        spaceGeneration = UUID()
        spaceMoveTask?.cancel()
        spaceMoveTask = nil
        guard space.joined else { return }
        if let conversationId = spaceConversationId {
            // R1-W2G D46 - leave-time flush of the optimistic target (drag
            // frames past the last throttled emit never wrote through).
            storeLastPosition(roomId: conversationId, x: space.targetX, y: space.targetY)
            emitRoom(.spaceLeave, VoiceRoomWire.spaceLeave(conversationId: conversationId))
        }
        space.leave()
        spaceConversationId = nil
    }

    /// SP-3 - tap-to-move AND drag share this: clamp + optimistic target
    /// + 80 ms throttle; the emit fires only when the throttle allows.
    public func moveSpace(x: Double, y: Double) {
        guard ownsSession, x.isFinite, y.isFinite, space.joined, let conversationId = spaceConversationId else { return }
        if case .emit(let cx, let cy) = space.localMove(x: x, y: y, nowMs: nowMs()) {
            emitSpaceMove(conversationId, x: cx, y: cy)
        }
        spaceMoveTask?.cancel()
        let ticket = spaceGeneration
        spaceMoveTask = Task { [weak self] in
            do { try await Task.sleep(nanoseconds: 80_000_000) } catch { return }
            guard let self, self.ownsSession, self.spaceGeneration == ticket, self.space.joined,
                  self.spaceConversationId == conversationId else { return }
            if case .emit(let cx, let cy) = self.space.flushMove(nowMs: self.nowMs()) {
                self.emitSpaceMove(conversationId, x: cx, y: cy)
            }
        }
    }

    private func emitSpaceMove(_ conversationId: String, x: Double, y: Double) {
        storeLastPosition(roomId: conversationId, x: x, y: y)
        emitRoom(.spaceMove, VoiceRoomWire.spaceMove(conversationId: conversationId, x: x, y: y))
    }

    // R1-W2G D46 - durable last-position cache ("space:lastpos:<roomId>",
    // JSON-encoded SpaceLastPosition; direct defaults writes, the same
    // pattern the captions toggle uses - the ONLY persisted artefacts of
    // the rooms feature).

    private func loadLastPosition(roomId: String) -> SpaceLastPosition? {
        guard ownsSession, let data = defaults.data(forKey: scopedPositionKey(roomId)) else { return nil }
        return try? JSONDecoder().decode(SpaceLastPosition.self, from: data)
    }

    private func storeLastPosition(roomId: String, x: Double, y: Double) {
        guard ownsSession, x.isFinite, y.isFinite,
              let data = try? JSONEncoder().encode(SpaceLastPosition(x: x, y: y)) else { return }
        defaults.set(data, forKey: scopedPositionKey(roomId))
    }

    private func scopedPositionKey(_ roomId: String) -> String {
        let origin = ownerGateway.absoluteString
        return PulsePrefs.spaceLastPositionKey("\(origin.utf8.count):\(origin):\(ownerId.utf8.count):\(ownerId):\(roomId)")
    }

    /// The space conversation id - SpaceModel is pure (no wire ids), so
    /// the session carries it alongside.
    private var spaceConversationId: String?
    private var spaceGeneration = UUID()
    private var spaceMoveTask: Task<Void, Never>?

    // surface lifecycle

    /// The conversation the open surface belongs to - captured at open()
    /// (joinVoice/joinStage/joinSpace set the ids BEFORE opening), so an
    /// in-surface leave keeps the surface's Join card pointed at the right
    /// room and the fullScreenCover host can pass it to the surfaces.
    @Published public private(set) var surfaceConversationId: String?

    public func open(_ surface: Surface) {
        if self.surface != surface {
            cancelPendingMicrophoneRequest()
            setPtt(on: false)
        }
        self.surface = surface
        surfaceConversationId = currentConversationId(for: surface)
    }

    /// The conversation id backing one surface kind at this moment.
    public func currentConversationId(for surface: Surface) -> String? {
        switch surface {
        case .voice: return voice.conversationId
        case .stage: return stage.conversationId
        case .space: return spaceConversationId
        }
    }

    /// VR-1 entry state - true when ANY room kind of this conversation is
    /// joined (the chat header mic tints active; the live pill additionally
    /// requires a closed surface and is voice-specific).
    public func isInRoom(_ conversationId: String) -> Bool {
        if voice.conversationId == conversationId, voice.status != .idle { return true }
        if stage.joined, stage.conversationId == conversationId { return true }
        if space.joined, spaceConversationId == conversationId { return true }
        return false
    }

    /// Surface close: voice membership SURVIVES (VR-1); stage close emits
    /// stage:leave (ST-7); space close emits space:leave (SP-1).
    public func closeSurface() {
        let closing = surface
        cancelPendingMicrophoneRequest()
        setPtt(on: false)
        surface = nil
        surfaceConversationId = nil
        if closing == .voice && voice.status == .joining { leaveVoice() }
        if closing == .stage { leaveStage() }
        if closing == .space { leaveSpace() }
    }

    // connection transitions (VR-8 / ST-8 / SP-5)

    private func handleConnection(connected: Bool) {
        voice.setConnected(connected)
        if connected {
            space.noteConnected()
            // Re-join on every successful (re)connect.
            if stage.joined {
                emitStageJoin(asHost: stage.wasHost, restore: true) // remembered role (ST-8)
                if let conversationId = stage.conversationId { emitVoiceJoin(conversationId: conversationId) }
            } else if voice.userJoinedVoice, let conversationId = voice.conversationId {
                emitVoiceJoin(conversationId: conversationId)
            }
            if space.joined, let conversationId = spaceConversationId {
                emitRoom(.spaceJoin, VoiceRoomWire.spaceJoin(
                    conversationId: conversationId,
                    userId: viewerId,
                    name: viewerName,
                    username: viewerUsername,
                    color: viewerColor,
                ))
            }
        } else {
            // Chunks are DROPPED (never queued) while disconnected (VR-4):
            // force the gate off and release the PTT honestly.
            if voice.transmitting {
                stopTransmitting(emitPttOff: true)
            }
            for peer in voice.roster { engine.resetPeer(peer.id) }
            voice.playback = [:]
            cancelCaptionGeneration()
            accumulator.clear()
            captions = []
            space.noteDisconnected() // FIX #5 - attempts → honest error
        }
    }

    // emit funnels

    private func emitRoom(_ event: PulseSocketEvents, _ payload: [String: Any]) {
        guard ownsSession else { return }
        session.emitRoomSignal(event: event.rawValue, payload: payload)
    }

    private func emitVoiceJoin(conversationId: String? = nil) {
        let conversation = conversationId ?? voice.conversationId
        guard let conversation else { return }
        var payload = VoiceRoomWire.voiceJoin(conversationId: conversation, userId: viewerId,
            name: viewerName, username: viewerUsername, color: viewerColor)
        if session.roomCaptionsUseDeviceRecognition {
            payload["plane"] = stage.joined && stage.conversationId == conversation ? "stage" : "voice"
        }
        emitRoom(.voiceJoin, payload)
    }

    private func emitVoiceLeave() {
        guard let conversation = voice.conversationId else { return }
        emitRoom(.voiceLeave, VoiceRoomWire.voiceLeave(conversationId: conversation))
    }

    private func emitVoicePtt(on: Bool) {
        guard let conversation = voice.conversationId else { return }
        emitRoom(.voicePtt, VoiceRoomWire.voicePtt(conversationId: conversation, userId: viewerId, on: on))
    }

    /// The seat existed only for a stage/space context - release without
    /// touching the user's voice-room intent.
    private func releaseVoiceSeat(sendRemote: Bool = true) {
        invalidateAudioAttempt()
        if sendRemote, let conversation = voice.conversationId {
            emitRoom(.voiceLeave, VoiceRoomWire.voiceLeave(conversationId: conversation))
        }
        voice.leave()
        engine.stopCapture()
        microphoneReady = false
        audioIssue = nil
        micIssue = nil
        captions = []
        accumulator.clear()
    }
}
