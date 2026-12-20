import AVFoundation
import SwiftUI
import Combine

/// Wave 2 voice notes (spec §1 rows 1/11/12/13/15) - everything behind the
/// composer's mic surface and the interactive voice bubble (D31 hold-to-
/// record since R1-W2E):
///   • `VoiceMath` - the pure duration/rounding contract (unit-tested) plus
///     the 10-minute auto-send ceiling.
///   • `VoiceRecorder` - hold-to-record AAC recorder → cache file
///     voice-<uuid>.m4a (44.1 kHz mono, metering on for the live waveform,
///     kind "audio" so /transcribe works - the web bug this mirrors is
///     sending kind text).
///   • Bounded measurement from an authorized playback copy, or plain progress.
///   • `VoicePlaybackManager` - ONE active AVAudioPlayer keyed by messageId,
///     100 ms Timer recomputing progress (no CADisplayLink), persisted rate
///     chip 1x → 1.5x → 2x (UserDefaults "pulse.voiceRate").
///   • `VoiceBubble` / `VoiceRecordingBar` / `VoiceLiveWaveform` - the UI
///     surfaces (received bubble, hold bar with live bars).
/// Neither class is actor-isolated: AVAudioRecorder/AVAudioPlayer tolerate
/// main-actor driving, and the owning RoomViewModel deallocates on the main
/// thread - a plain deinit teardown keeps Swift 5.10 isolation rules happy.
enum VoiceMath {
    /// Recording floor - shorter takes are discarded (spec §1 row 11).
    static let minimumSendMs: Double = 600

    /// Recording ceiling - the server refuses durationMs > 600000 (messages
    /// route "durationMs must be a number between 0 and 600000"). A hold that
    /// reaches the cap auto-sends the take instead of clipping mid-air (D31).
    static let maximumSendMs: Double = 600_000

    /// Live hold-to-record waveform - number of amplitude bars rendered (D31).
    static let liveWaveformBars = 40

    /// `max(1, Int((elapsed/100).rounded()*100))` - the exact web rounding:
    /// quantize to 100 ms, never send 0.
    static func roundedDurationMs(fromElapsedMs elapsed: Double) -> Double {
        let quantized = Int((elapsed / 100).rounded() * 100)
        return Double(max(1, quantized))
    }

    /// Whether a take must be discarded instead of sent.
    static func isTooShort(_ elapsedMs: Double) -> Bool {
        elapsedMs < minimumSendMs
    }
}

/// D31 - the exact web `voiceBars` bubble waveform (chat-room.tsx:6232),
/// ported bit-for-bit so all three surfaces render IDENTICAL decorative bars
/// for the same message id (the payload carries NO waveform - web derives it
/// client-side from the id, natives mirror that):
///   1. `hashString` (pulse-utils.ts:59) - Int32-wrap h*31+code over UTF-16
///      code units (exactly JS `charCodeAt`), then abs (Int32.min → 2^31).
///   2. LCG loop `h = (h*1103515245 + 12345) % 2147483648` - JS `%` is fmod on
///      DOUBLES (h*1.1e9 exceeds 2^53, so this must be Double math - Int64
///      would silently diverge from the web).
///   3. bar = round(28 + v*72) with v in 0…1 → heights 28…100 (%).
enum VoiceWaveform {
    static func bars(for seed: String, count: Int = 26) -> [Int] {
        var hash: Int32 = 0
        for unit in seed.utf16 {
            hash = (hash &* 31) &+ Int32(unit)
        }
        var h = hash == Int32.min ? 2_147_483_648.0 : Double(abs(hash))
        var bars: [Int] = []
        bars.reserveCapacity(max(0, count))
        for _ in 0..<max(0, count) {
            h = (h * 1_103_515_245.0 + 12_345.0).truncatingRemainder(dividingBy: 2_147_483_648.0)
            let v = abs(h) / 2_147_483_648.0
            // Web Math.round == floor(x + 0.5) - half-up toward +∞.
            bars.append(Int((28.0 + v * 72.0 + 0.5).rounded(.down)))
        }
        return bars
    }
}

/// Optional envelope of the already authorized local playback copy. Nothing
/// is fetched or derived before play, retained after dismissal, or uploaded.
private enum LocalVoiceEnvelope {
    nonisolated static func measure(_ url: URL) -> [Float]? {
        guard !Task.isCancelled,
              let file = try? AVAudioFile(forReading: url, commonFormat: .pcmFormatFloat32, interleaved: false) else { return nil }
        let format = file.processingFormat
        let rate = format.sampleRate
        let frames = file.length
        guard rate.isFinite, (8_000...96_000).contains(rate), (1...8).contains(Int(format.channelCount)),
              frames > 0, Double(frames) <= rate * 600.25,
              let window = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: 4_096) else { return nil }
        let channels = Int(format.channelCount), count = 26
        let sampleStride = max(1, Int(rate / 1_400))
        let limit = ProcessInfo.processInfo.systemUptime + 2.5
        var energy = Array(repeating: Double(0), count: count)
        var samples = Array(repeating: 0, count: count)
        var offset: AVAudioFramePosition = 0
        do {
            while offset < frames {
                guard !Task.isCancelled, ProcessInfo.processInfo.systemUptime < limit else { return nil }
                try file.read(into: window, frameCount: AVAudioFrameCount(min(Int64(window.frameCapacity), frames - offset)))
                let read = Int(window.frameLength)
                guard read > 0, let channelsData = window.floatChannelData else { return nil }
                for index in stride(from: 0, to: read, by: sampleStride) {
                    let position = offset + Int64(index)
                    let bin = min(count - 1, Int(position * Int64(count) / frames))
                    for channel in 0..<channels {
                        let value = Double(channelsData[channel][index])
                        guard value.isFinite else { continue }
                        let sample = min(1, max(-1, value))
                        energy[bin] += sample * sample
                        samples[bin] += 1
                    }
                }
                offset += Int64(read)
            }
        } catch { return nil }
        guard !Task.isCancelled, samples.allSatisfy({ $0 > 0 }) else { return nil }
        let rms = zip(energy, samples).map { sqrt($0.0 / Double($0.1)) }
        let normalizer = max(0.06, rms.max() ?? 0)
        return rms.map { Float(min(1, $0 / normalizer)) }
    }
}


enum VoiceRecorderError: LocalizedError {
    case startFailed

    var errorDescription: String? {
        switch self {
        case .startFailed: return "Recording could not start"
        }
    }
}

/// Tap-to-start recorder - the mic button STARTS immediately (web parity,
/// no hold-to-talk). Files land in tmp; the send path reads + deletes them.
final class VoiceRecorder {
    private(set) var fileURL: URL?
    private var recorder: AVAudioRecorder?
    private let ownershipToken = UUID()
    private var savedSession: (AVAudioSession.Category, AVAudioSession.Mode, AVAudioSession.CategoryOptions)?

    private func releaseSession() {
        guard let saved = savedSession else { return }
        let audio = AVAudioSession.sharedInstance()
        try? audio.setCategory(saved.0, mode: saved.1, options: saved.2)
        try? audio.setActive(false, options: [.notifyOthersOnDeactivation])
        savedSession = nil
        PulseAudioOwnership.shared.release(ownershipToken)
    }

    /// Mic permission - TCC prompt on first use (NSMicrophoneUsageDescription
    /// already ships in project.yml). `requestRecordPermission` is soft-
    /// deprecated on iOS 17 in favor of AVAudioApplication; the legacy call
    /// keeps the tree compiling across every runner SDK.
    static func requestPermission() async -> Bool {
        await withCheckedContinuation { (continuation: CheckedContinuation<Bool, Never>) in
            AVAudioSession.sharedInstance().requestRecordPermission { granted in
                continuation.resume(returning: granted)
            }
        }
    }

    /// Configures the session (playAndRecord so the player keeps working),
    /// builds the AAC recorder and starts metering. Throws on TCC/session
    /// failure - the caller toasts honestly.
    func start(beforeCapture: ((URL) throws -> Void)? = nil) throws {
        try start(profileClip: false, beforeCapture: beforeCapture)
    }

    func startProfileClip() throws { try start(profileClip: true, beforeCapture: nil) }

    private func start(profileClip: Bool, beforeCapture: ((URL) throws -> Void)?) throws {
        guard recorder == nil else { return }
        guard PulseAudioOwnership.shared.acquire(ownershipToken) else {
            throw NSError(domain: "PulseAudio", code: 1, userInfo: [NSLocalizedDescriptionKey: "Leave your call or live room before recording."])
        }
        let audio = AVAudioSession.sharedInstance()
        savedSession = (audio.category, audio.mode, audio.categoryOptions)
        var started = false
        defer { if !started { releaseSession() } }
        try audio.setCategory(.playAndRecord, mode: .default)
        try audio.setActive(true)
        let fileExtension = profileClip ? "wav" : "m4a"
        let url = FileManager.default.temporaryDirectory
            .appendingPathComponent("voice-\(UUID().uuidString).\(fileExtension)")
        defer { if !started { try? FileManager.default.removeItem(at: url) } }
        let settings: [String: Any] = profileClip ? [
            AVFormatIDKey: kAudioFormatLinearPCM,
            AVSampleRateKey: 16000,
            AVNumberOfChannelsKey: 1,
            AVLinearPCMBitDepthKey: 16,
            AVLinearPCMIsBigEndianKey: false,
            AVLinearPCMIsFloatKey: false,
        ] : [
            AVFormatIDKey: kAudioFormatMPEG4AAC,
            AVSampleRateKey: 44100,
            AVNumberOfChannelsKey: 1,
            // Bound a full ten-minute note below the gateway's encoded limit.
            AVEncoderBitRateKey: 32_000,
            AVEncoderAudioQualityKey: AVAudioQuality.high.rawValue,
        ]
        let recorder = try AVAudioRecorder(url: url, settings: settings)
        // D31 - metering feeds the live hold-to-record waveform bars.
        recorder.isMeteringEnabled = true
        try beforeCapture?(url)
        guard (profileClip ? recorder.record(forDuration: 15) : recorder.record()) else {
            throw VoiceRecorderError.startFailed
        }
        try? FileManager.default.setAttributes([.protectionKey: FileProtectionType.complete], ofItemAtPath: url.path)
        self.recorder = recorder
        fileURL = url
        started = true
    }

    /// D31 - current input level in dB (−160…0) for the live waveform.
    /// Returns nil when no recorder is active.
    func averagePower() -> Float? {
        guard let recorder, recorder.isRecording else { return nil }
        recorder.updateMeters()
        return recorder.averagePower(forChannel: 0)
    }

    /// Stops metering and KEEPS the file (send path).
    func stop() {
        recorder?.stop()
        recorder = nil
        releaseSession()
    }

    /// Stops metering and DELETES the file (cancel / too-short paths).
    func cancel() {
        recorder?.stop()
        recorder = nil
        releaseSession()
        if let fileURL {
            try? FileManager.default.removeItem(at: fileURL)
        }
        fileURL = nil
    }

    deinit {
        recorder?.stop()
        releaseSession()
    }
}

/// Minimal player seam so refusal/resume/replay behavior is testable without audio hardware.
protocol VoiceNotePlaying: AnyObject {
    var enableRate: Bool { get set }
    var rate: Float { get set }
    var currentTime: TimeInterval { get set }
    var duration: TimeInterval { get }
    var isPlaying: Bool { get }
    func prepareToPlay() -> Bool
    func play() -> Bool
    func pause()
    func stop()
}

extension AVAudioPlayer: VoiceNotePlaying {}

/// RoomViewModel-owned playback - exactly one voice note sounds at a time;
/// starting another message stops the previous one. `state` drives the
/// waveform recolor + play/pause glyph; the rate chip persists globally
/// (spec §1 row 12 - UserDefaults "pulse.voiceRate").
final class VoicePlaybackManager: ObservableObject {
    struct PlaybackState: Equatable {
        let messageId: String
        /// 0…1 through the clip (currentTime / duration).
        let progress: Double
        let playing: Bool
        let rate: Float
        var waveform: [Float]? = nil
    }

    static let rateKey = "pulse.voiceRate"
    static let rates: [Float] = [1.0, 1.5, 2.0]
    static let defaultRate: Float = 1.0

    @Published private(set) var state: PlaybackState?

    private var player: (any VoiceNotePlaying)?
    private let makePlayer: (URL) throws -> any VoiceNotePlaying

    init(makePlayer: @escaping (URL) throws -> any VoiceNotePlaying = { try AVAudioPlayer(contentsOf: $0) }) {
        self.makePlayer = makePlayer
    }
    private var activeId: String?
    private var ticker: Timer?

    static func storedRate(defaults: UserDefaults = .standard) -> Float {
        let raw = defaults.float(forKey: rateKey)
        return rates.contains(raw) ? raw : defaultRate
    }

    /// 1x → 1.5x → 2x → 1x (spec §1 row 12).
    static func nextRate(after rate: Float) -> Float {
        let index = rates.firstIndex(of: rate) ?? 0
        return rates[(index + 1) % rates.count]
    }

    /// Starts (or restarts from zero) playback of a downloaded local file.
    /// enableRate must be set BEFORE prepareToPlay for the rate chip to work.
    @discardableResult
    func start(messageId: String, localURL: URL, rate: Float, maximumDuration: TimeInterval? = nil) -> Bool {
        stop()
        let player: any VoiceNotePlaying
        do { player = try makePlayer(localURL) }
        catch { return false }
        player.enableRate = true
        player.rate = rate
        guard player.prepareToPlay(),
              maximumDuration.map({ player.duration.isFinite && player.duration > 0 && player.duration <= $0 }) ?? true,
              player.play() else { player.stop(); return false }
        self.player = player
        activeId = messageId
        state = PlaybackState(messageId: messageId, progress: 0, playing: true, rate: rate)
        startTicker()
        return true
    }

    func setWaveform(_ waveform: [Float], for messageId: String) {
        guard waveform.count == 26, var current = state, current.messageId == messageId else { return }
        current.waveform = waveform
        state = current
    }

    func pause() {
        stopTicker()
        player?.pause()
        if let state {
            self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: false, rate: state.rate, waveform: state.waveform)
        }
    }

    @discardableResult
    func resume() -> Bool {
        guard let player, let state else { return false }
        let started = player.play()
        self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: started, rate: state.rate, waveform: state.waveform)
        if started { startTicker() } else { stopTicker() }
        return started
    }

    /// Mid-clip rate change (chip tap) - takes effect immediately on AVAudioPlayer.
    func setRate(_ rate: Float) {
        player?.rate = rate
        if let state {
            self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: state.playing, rate: rate, waveform: state.waveform)
        }
    }

    /// Reposition the already loaded clip without acquiring audio or starting it.
    @discardableResult
    func seek(messageId: String, fraction: Double) -> Bool {
        guard fraction.isFinite, activeId == messageId, let player, var current = state,
              current.messageId == messageId, player.duration.isFinite, player.duration > 0 else { return false }
        let bounded = min(1, max(0, fraction))
        player.currentTime = bounded * player.duration
        current = PlaybackState(messageId: current.messageId, progress: bounded,
                                playing: player.isPlaying, rate: current.rate, waveform: current.waveform)
        state = current
        return true
    }

    /// Finished clip → replay from the top without re-downloading.
    @discardableResult
    func replay() -> Bool {
        guard let player, let activeId else { return false }
        player.currentTime = 0
        let started = player.play()
        state = PlaybackState(messageId: activeId, progress: 0, playing: started, rate: state?.rate ?? Self.defaultRate, waveform: state?.waveform)
        if started { startTicker() } else { stopTicker() }
        return started
    }

    /// Halts everything and clears the active state (message switch, room exit).
    func stop() {
        stopTicker()
        player?.stop()
        player = nil
        activeId = nil
        state = nil
    }

    // 100 ms sweep - recomputes progress while playing; on natural end the
    // bars stay fully painted (progress 1) and the ticker halts.
    private func startTicker() {
        stopTicker()
        let timer = Timer(timeInterval: 0.1, repeats: true) { [weak self] _ in
            self?.tick()
        }
        RunLoop.main.add(timer, forMode: .common)
        ticker = timer
    }

    private func stopTicker() {
        ticker?.invalidate()
        ticker = nil
    }

    private func tick() {
        guard let player, let activeId else {
            stop()
            return
        }
        let duration = max(player.duration, 0.0001)
        let progress = min(1, max(0, player.currentTime / duration))
        let playing = player.isPlaying
        if !playing && progress >= 0.999 {
            state = PlaybackState(messageId: activeId, progress: 1, playing: false, rate: state?.rate ?? Self.defaultRate, waveform: state?.waveform)
            stopTicker()
        } else {
            state = PlaybackState(messageId: activeId, progress: progress, playing: playing, rate: state?.rate ?? Self.defaultRate, waveform: state?.waveform)
            if !playing { stopTicker() }
        }
    }

    deinit {
        ticker?.invalidate()
        player?.stop()
    }
}


@MainActor
final class PrivateChatVoicePlayback: ObservableObject {
    struct Source: Equatable {
        let scope: PulseProfileSignedScope
        let id: String
        let path: String
        let expiry: String?
        let parent: String?
        let accountStore: ObjectIdentifier
    }

    @Published private(set) var state: VoicePlaybackManager.PlaybackState?
    @Published private(set) var loadingId: String?
    private let player = VoicePlaybackManager()
    private var stateObservation: AnyCancellable?
    private var visibilityObservation: AnyCancellable?
    private var inboxObservation: AnyCancellable?
    private var task: Task<Void, Never>?
    private var watchdog: Task<Void, Never>?
    private var proofWatch: Task<Void, Never>?
    private var envelopeTask: Task<Void, Never>?
    private var ticket = UUID()
    private var active: Source?
    private var copy: URL?
    private var approvedCopy: PulseMediaOpener.ReviewedAttachment?
    private var permittedUntil: TimeInterval = 0
    private var lease: PulseProfilePlaybackLease?

    init() {
        stateObservation = player.$state.sink { [weak self] value in
            guard let self else { return }
            state = value
            if value?.playing == false {
                proofWatch?.cancel(); proofWatch = nil
                if let held = lease {
                    lease = nil
                    held.finish()
                }
            }
        }
    }

    static func source(_ message: WireChatMessage, _ session: PulseSession) -> Source? {
        guard session.ready, session.isForeground, message.kind == "audio", message.deletedAt == nil,
              message.viewOnce != true, !message.id.hasPrefix("local_"),
              message.expiresAt.map({ PulseFormat.date($0).map { $0 > Date() } ?? false }) ?? true,
              let audioPath = message.audioPath, let store = session.store,
              let scope = PulseProfileSignedScope(session.sessionGeneration, session.api,
                                                   viewer: session.viewer?.id, subject: message.conversationId)
        else { return nil }
        return Source(scope: scope, id: message.id, path: audioPath, expiry: message.expiresAt,
                      parent: message.parentId, accountStore: ObjectIdentifier(store))
    }

    private func stillOwns(_ value: Source, message: WireChatMessage, session: PulseSession, checkRow: Bool = true) -> Bool {
        guard active == value, Self.source(message, session) == value else { return false }
        if let root = value.parent, session.threadAccessDenied(rootId: root) { return false }
        guard checkRow else { return true }
        guard let store = session.store, (try? store.isDmRetired(value.scope.subject)) == false,
              let current = try? store.message(id: value.id), Self.source(current, session) == value else { return false }
        if let root = value.parent {
            guard let parent = try? store.message(id: root),
                  PulseRemediationLogic.threadRootAvailable(parent, roomId: value.scope.subject, rootId: root) else { return false }
        }
        return true
    }

    func toggle(_ message: WireChatMessage, session: PulseSession, presented: Source, rate: Float) {
        guard Self.source(message, session) == presented else { stop(); return }
        if active == presented, stillOwns(presented, message: message, session: session) {
            if loadingId == presented.id { stop(); return }
            if let state, state.messageId == presented.id {
                if state.playing { player.pause(); return }
                guard let reviewed = approvedCopy else { fail(session); return }
                let proof = ticket, client = session.api
                loadingId = presented.id
                task = Task { [weak self, weak session] in
                    guard let self, let session else { return }
                    defer { if ticket == proof { task = nil; loadingId = nil } }
                    do {
                        guard try await renewProof(reviewed, client: client, ticket: proof,
                                                   presented: presented, message: message, session: session) else {
                            if ticket == proof, !Task.isCancelled { loseServerAccess(session) }
                            return
                        }
                        guard claim() else { session.toasts.show("Audio is in use."); return }
                        let started = state.progress >= 0.999 ? player.replay() : player.resume()
                        if started {
                            startProofWatch(reviewed, client: client, ticket: proof,
                                            presented: presented, message: message, session: session)
                        } else { fail(session) }
                    } catch {
                        if ticket == proof, !Task.isCancelled { loseServerAccess(session) }
                    }
                }
                return
            }
        }

        stop()
        active = presented
        guard stillOwns(presented, message: message, session: session) else {
            stop()
            session.toasts.show("This voice note is no longer available.")
            return
        }
        let proof = ticket
        let client = session.api
        loadingId = presented.id
        visibilityObservation = session.messageVisibilityClock.sink { [weak self, weak session] _ in
            guard let self, let session, self.ticket == proof else { return }
            if !self.stillOwns(presented, message: message, session: session) { self.stop() }
        }
        inboxObservation = session.inboxSnapshots.sink { [weak self] rooms in
            guard let self, self.ticket == proof else { return }
            if !rooms.contains(where: { $0.id == presented.scope.subject }) { self.stop() }
        }
        watchdog = Task { [weak self, weak session] in
            var step = 0
            while !Task.isCancelled, let session, self?.ticket == proof {
                guard self?.stillOwns(presented, message: message, session: session, checkRow: step % 6 == 0) == true else {
                    self?.stop(); return
                }
                if let self, state?.playing == true, ProcessInfo.processInfo.systemUptime >= permittedUntil {
                    loseServerAccess(session); return
                }
                step += 1
                do { try await Task.sleep(for: .milliseconds(180)) } catch { return }
            }
        }
        task = Task { [weak self, weak session] in
            var pending: URL?
            defer {
                if let pending { try? FileManager.default.removeItem(at: pending.deletingLastPathComponent()) }
                if let self, self.ticket == proof { self.task = nil; self.loadingId = nil }
            }
            do {
                let reviewed = try await PulseMediaOpener.scopedVoice(message, client: client)
                pending = reviewed.url
                guard let session, let self, ticket == proof, !Task.isCancelled,
                      stillOwns(presented, message: message, session: session) else { return }
                permittedUntil = deadline(requestedAt: reviewed.reviewedAt, server: reviewed.expiresAt, message: message)
                guard ProcessInfo.processInfo.systemUptime < permittedUntil else { loseServerAccess(session); return }
                guard claim() else { stop(); session.toasts.show("Audio is in use."); return }
                copy = reviewed.url
                approvedCopy = reviewed
                pending = nil
                if player.start(messageId: message.id, localURL: reviewed.url, rate: rate, maximumDuration: 600.25) {
                    startProofWatch(reviewed, client: client, ticket: proof,
                                    presented: presented, message: message, session: session)
                    resolveEnvelope(reviewed.url, proof: proof, presented: presented, message: message, session: session)
                } else { fail(session) }
            } catch {
                if let self, let session, self.ticket == proof, !Task.isCancelled { self.fail(session) }
            }
        }
    }

    private func deadline(requestedAt: TimeInterval, server: Date?, message: WireChatMessage) -> TimeInterval {
        let now = ProcessInfo.processInfo.systemUptime
        let expiry = [server, message.expiresAt.flatMap(PulseFormat.date)].compactMap { $0 }.min()
        return min(requestedAt + 8, now + max(0, min(8, expiry?.timeIntervalSinceNow ?? 8)))
    }

    private func renewProof(_ reviewed: PulseMediaOpener.ReviewedAttachment, client: PulseAPIClient, ticket proof: UUID,
                            presented: Source, message: WireChatMessage, session: PulseSession) async throws -> Bool {
        guard ticket == proof, copy == reviewed.url,
              stillOwns(presented, message: message, session: session) else { return false }
        let requestedAt = ProcessInfo.processInfo.systemUptime
        guard state?.playing != true || requestedAt < permittedUntil else { return false }
        let expiry = try await client.confirmDownloadedRoomAttachment(room: message.conversationId, message: message.id,
            mime: reviewed.mime, length: reviewed.byteLength, digest: reviewed.digest, timeoutCap: 3.5)
        let now = ProcessInfo.processInfo.systemUptime
        guard !Task.isCancelled, ticket == proof, copy == reviewed.url,
              stillOwns(presented, message: message, session: session),
              state?.playing != true || now < permittedUntil else { return false }
        let next = deadline(requestedAt: requestedAt, server: expiry, message: message)
        guard next > now else { return false }
        permittedUntil = next
        return true
    }

    private func startProofWatch(_ reviewed: PulseMediaOpener.ReviewedAttachment, client: PulseAPIClient, ticket proof: UUID,
                                 presented: Source, message: WireChatMessage, session: PulseSession) {
        proofWatch?.cancel()
        proofWatch = Task { [weak self, weak session] in
            while !Task.isCancelled {
                guard let self, let session, ticket == proof, state?.playing == true else { return }
                let wait = max(1, min(4.5, permittedUntil - ProcessInfo.processInfo.systemUptime - 3.5))
                do {
                    try await Task.sleep(for: .seconds(wait))
                    guard !Task.isCancelled, ticket == proof, state?.playing == true else { return }
                    let renewed = try await renewProof(reviewed, client: client, ticket: proof,
                                                       presented: presented, message: message, session: session)
                    if !renewed {
                        if ticket == proof, !Task.isCancelled { loseServerAccess(session) }
                        return
                    }
                } catch {
                    if ticket == proof, !Task.isCancelled { loseServerAccess(session) }
                    return
                }
            }
        }
    }

    private func loseServerAccess(_ session: PulseSession) {
        stop()
        session.toasts.show("Voice note access could not be confirmed.")
    }

    private func resolveEnvelope(_ file: URL, proof: UUID, presented: Source,
                                 message: WireChatMessage, session: PulseSession) {
        envelopeTask?.cancel()
        envelopeTask = Task { [weak self, weak session] in
            let worker = Task.detached(priority: .utility) { LocalVoiceEnvelope.measure(file) }
            let measured = await withTaskCancellationHandler(operation: { await worker.value }, onCancel: { worker.cancel() })
            guard let self, ticket == proof else { return }
            envelopeTask = nil
            guard !Task.isCancelled, let session, let measured, copy == file,
                  stillOwns(presented, message: message, session: session) else { return }
            player.setWaveform(measured, for: message.id)
        }
    }

    private func claim() -> Bool {
        guard ProcessInfo.processInfo.systemUptime < permittedUntil else { return false }
        if lease?.active == true { return true }
        lease = PulseProfilePlaybackLease.begin { [weak self] in self?.stop() }
        return lease != nil
    }

    func setRate(_ rate: Float) { player.setRate(rate) }

    func seek(_ fraction: Double, message: WireChatMessage, session: PulseSession) {
        guard let original = active, original.id == message.id, loadingId == nil,
              stillOwns(original, message: message, session: session) else { return }
        _ = player.seek(messageId: original.id, fraction: fraction)
    }

    func revoke(messageId: String) {
        if active?.id == messageId { stop() }
    }

    func stop() {
        ticket = UUID()
        task?.cancel(); task = nil
        watchdog?.cancel(); watchdog = nil
        proofWatch?.cancel(); proofWatch = nil
        permittedUntil = 0; approvedCopy = nil
        envelopeTask?.cancel(); envelopeTask = nil
        visibilityObservation?.cancel(); visibilityObservation = nil
        inboxObservation?.cancel(); inboxObservation = nil
        player.stop()
        let held = lease; lease = nil; held?.finish()
        if let copy { try? FileManager.default.removeItem(at: copy.deletingLastPathComponent()) }
        copy = nil; active = nil; loadingId = nil
    }

    private func fail(_ session: PulseSession) {
        stop()
        session.toasts.show("Voice note couldn’t play. Try again.")
    }

    deinit {
        task?.cancel(); watchdog?.cancel(); proofWatch?.cancel(); envelopeTask?.cancel()
        if let copy { try? FileManager.default.removeItem(at: copy.deletingLastPathComponent()) }
        if let lease { Task { @MainActor in lease.finish() } }
    }
}

/// Threads and Mirror use the same private playback model as the main river.
@MainActor
struct SignedChatVoice: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    let mine: Bool
    @StateObject private var playback = PrivateChatVoicePlayback()
    @State private var reviewed: PrivateChatVoicePlayback.Source?
    @AppStorage(VoicePlaybackManager.rateKey) private var storedRate = Double(VoicePlaybackManager.defaultRate)
    @Environment(\.scenePhase) private var phase

    // AppStorage supports Double. The audio player and the shared rate choices
    // still use Float and the same existing UserDefaults key.
    private var rate: Float {
        let saved = Float(storedRate)
        return VoicePlaybackManager.rates.contains(saved) ? saved : VoicePlaybackManager.defaultRate
    }

    private var source: PrivateChatVoicePlayback.Source? {
        phase == .active ? PrivateChatVoicePlayback.source(message, session) : nil
    }

    private var playAction: (() -> Void)? {
        guard let current = source, current == reviewed else { return nil }
        return { togglePlayback() }
    }

    private var renderedBubble: VoiceBubble {
        VoiceBubble(
            message: message,
            mine: mine,
            playback: playback.state,
            rate: rate,
            onPlayToggle: playAction,
            onRateCycle: { cycleRate() },
            onTranscribe: nil,
            onSeek: { seekPlayback(to: $0) },
            loading: playback.loadingId == message.id
        )
    }

    var body: some View {
        renderedBubble
            .modifier(PulseProfileOutputProtection(stop: { playback.stop() }))
            .onAppear { reviewed = source }
            .onChange(of: source) { _, next in replaceReviewedSource(with: next) }
            .onDisappear { replaceReviewedSource(with: nil) }
    }

    private func cycleRate() {
        let next = VoicePlaybackManager.nextRate(after: rate)
        storedRate = Double(next)
        playback.setRate(next)
    }

    private func seekPlayback(to fraction: Double) {
        guard let reviewed, reviewed == source else { return }
        playback.seek(fraction, message: message, session: session)
    }

    private func replaceReviewedSource(with next: PrivateChatVoicePlayback.Source?) {
        playback.stop()
        reviewed = next
    }

    private func togglePlayback() {
        guard let original = reviewed, original == source else { return }
        playback.toggle(message, session: session, presented: original, rate: rate)
    }
}

/// Interactive voice playback displays a measured local envelope or honest
/// progress, with duration, the global rate chip, and
/// the transcript strip (italic under a hairline, or the Transcribe pill -
/// spec §1 row 15, never on optimistic rows).
struct VoiceBubble: View {
    let message: WireChatMessage
    let mine: Bool
    let playback: VoicePlaybackManager.PlaybackState?
    let rate: Float
    let onPlayToggle: (() -> Void)?
    let onRateCycle: (() -> Void)?
    let onTranscribe: (() -> Void)?
    var onSeek: ((Double) -> Void)? = nil
    var loading = false

    @State private var editingPosition = false
    @State private var seekDraft: Double?
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var incomingInk: Color {
        botanicalTheme.seasonalAppearance != nil ? PulseTheme.emberGlowTop : PulseTheme.emerald
    }
    private var playbackInk: Color { mine ? .white : incomingInk }
    private var controlFill: Color { playbackInk.opacity(mine ? 0.18 : 0.12) }

    private var currentPlayback: VoicePlaybackManager.PlaybackState? {
        guard playback?.messageId == message.id else { return nil }
        return playback
    }
    private var isPlaying: Bool { currentPlayback?.playing == true }
    private var progress: Double {
        guard let value = currentPlayback?.progress, value.isFinite else { return 0 }
        return min(1, max(0, value))
    }

    private var currentPosition: Double { seekDraft ?? progress }
    private var canSeek: Bool { currentPlayback != nil && onSeek != nil }
    private var positionControl: Binding<Double> {
        Binding(get: { currentPosition }, set: { next in
            guard canSeek else { return }
            if editingPosition { seekDraft = next }
            else { onSeek?(next) } // accessibility and keyboard adjustments
        })
    }

    private var bars: [CGFloat]? {
        guard let waveform = currentPlayback?.waveform, waveform.count == 26 else { return nil }
        return waveform.map { CGFloat(3 + min(1, max(0, $0)) * 17) }
    }

    private var rateLabel: String {
        if rate == rate.rounded() { return "\(Int(rate))x" }
        return "\(rate)x"
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 8) {
                Button {
                    onPlayToggle?()
                } label: {
                    Group {
                        if loading { ProgressView().controlSize(.mini).tint(playbackInk).accessibilityHidden(true) }
                        else {
                            Image(systemName: isPlaying ? "pause.fill" : "play.fill")
                                .font(.system(size: 14, weight: .semibold)).foregroundStyle(playbackInk)
                        }
                    }
                        .frame(width: 32, height: 32)
                        .background(Circle().fill(controlFill))
                        .frame(width: 44, height: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(onPlayToggle == nil)
                .accessibilityLabel(loading ? "Cancel loading voice note" : isPlaying ? "Pause voice note" : "Play voice note")

                Spacer(minLength: 4)

                if let durationMs = message.durationMs {
                    Text(PulseFormat.duration(durationMs))
                        .font(.caption2.weight(.medium))
                        .foregroundStyle(mine ? Color.white.opacity(0.85) : .secondary)
                }

                Button {
                    onRateCycle?()
                } label: {
                    Text(rateLabel)
                        .font(.caption2.weight(.bold))
                        .foregroundStyle(playbackInk)
                        .padding(.horizontal, 9)
                        .padding(.vertical, 5)
                        .background(Capsule().fill(controlFill))
                        .frame(minWidth: 44, minHeight: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(onRateCycle == nil)
                .accessibilityLabel("Playback speed")
                .accessibilityValue(rateLabel)
            }
            Group {
                if let bars {
                    HStack(spacing: 2) {
                        ForEach(bars.indices, id: \.self) { index in
                            Capsule()
                                .fill(barColor(played: Double(index + 1) / Double(bars.count) <= currentPosition))
                                .frame(maxWidth: .infinity)
                                .frame(height: bars[index])
                        }
                    }
                } else if !canSeek {
                    ProgressView(value: progress).tint(playbackInk)
                }
            }
            .frame(maxWidth: 168)
            .accessibilityHidden(canSeek)
            if canSeek {
                Slider(value: positionControl, in: 0...1, onEditingChanged: { editing in
                    if editing { editingPosition = true; seekDraft = progress }
                    else {
                        let requested = seekDraft
                        editingPosition = false; seekDraft = nil
                        if let requested, canSeek { onSeek?(requested) }
                    }
                })
                .frame(maxWidth: 168, minHeight: 32)
                .tint(playbackInk)
                .accessibilityLabel("Voice note position")
                .accessibilityValue("\(Int(currentPosition * 100)) percent")
            }
            transcriptStrip
        }
        .onChange(of: canSeek) { _, _ in editingPosition = false; seekDraft = nil }
    }

    private func barColor(played: Bool) -> Color {
        if mine {
            return Color.white.opacity(played ? 1.0 : 0.45)
        }
        return incomingInk.opacity(played ? 1.0 : 0.35)
    }

    @ViewBuilder
    private var transcriptStrip: some View {
        if let transcript = message.transcript, !transcript.isEmpty {
            Divider()
                .background(mine ? Color.white.opacity(0.35) : Color.primary.opacity(0.1))
            Text(transcript)
                .font(.caption.italic())
                .foregroundStyle(mine ? Color.white.opacity(0.9) : .secondary)
                .fixedSize(horizontal: false, vertical: true)
        } else if onTranscribe != nil && !message.id.hasPrefix("local_") {
            Button {
                onTranscribe?()
            } label: {
                Label("Transcribe", systemImage: "text.bubble")
                    .font(.caption2.weight(.semibold))
                    .foregroundStyle(playbackInk)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(Capsule().fill(controlFill))
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(PulseButtonStyle())
        }
    }
}

/// Composer replacement while recording - cancel X, pulsing red dot, live
/// m:ss timer, LIVE amplitude waveform (D31) and the release hint. The send
/// affordance is the ALWAYS-MOUNTED trailing slot in the composer row (release
/// to send / slide left to cancel), so this bar carries no send button.
struct VoiceRecordingBar: View {
    let elapsedText: String
    /// Live mic levels (0…1), one sample per 100 ms tick (D31).
    var amplitudes: [Double] = []
    /// True while the finger slid left past the cancel threshold.
    var cancelArmed: Bool = false
    /// True while the take is uploading - the bar freezes with a spinner.
    var sending: Bool = false
    var holding: Bool = true
    var still: Bool = false
    let onCancel: () -> Void

    var body: some View {
        HStack(spacing: 10) {
            Button {
                onCancel()
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .font(.system(size: 26))
                    .foregroundStyle(.secondary)
                    .frame(width: 44, height: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(PulseButtonStyle())
            .disabled(sending)
            .accessibilityLabel("Discard recording")

            PulsingRedDot(still: still)
                .accessibilityHidden(true)

            Text(elapsedText)
                .font(.callout.monospacedDigit().weight(.semibold))
                .foregroundStyle(.primary)
                .frame(minWidth: 44, alignment: .leading)
                .accessibilityLabel(Text("Recording, \(elapsedText)"))

            ViewThatFits(in: .horizontal) {
                VoiceLiveWaveform(amplitudes: amplitudes).fixedSize()
                Color.clear.frame(width: 0, height: 1)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .accessibilityHidden(true)

            if sending {
                ProgressView().controlSize(.small)
            } else if cancelArmed {
                Text("‹ Release to cancel")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.red)
            } else {
                Text(holding ? "Release to send" : "Send or discard")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 8)
        .background(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial))
        .transition(.move(edge: .bottom).combined(with: .opacity))
    }
}

/// D31 live hold-to-record waveform - one capsule bar per amplitude sample
/// (the room view model keeps the last VoiceMath.liveWaveformBars). Heights
/// are a pure function of the recorded levels (3…18pt), nothing random.
struct VoiceLiveWaveform: View {
    let amplitudes: [Double]

    var body: some View {
        HStack(alignment: .center, spacing: 2) {
            ForEach(0..<VoiceMath.liveWaveformBars, id: \.self) { index in
                let level = index < amplitudes.count ? amplitudes[index] : 0.06
                Capsule()
                    .fill(Color.red.opacity(0.75))
                    .frame(width: 2.5, height: 3 + level * 15)
            }
        }
    }
}

/// Do not construct a repeating animation when either motion preference is off.
struct PulsingRedDot: View {
    @Environment(\.accessibilityReduceMotion) private var systemStill
    var still = false
    var body: some View {
        if systemStill || still {
            Circle().fill(.red).frame(width: 10, height: 10)
        } else {
            AnimatedRecordingDot()
        }
    }
}

private struct AnimatedRecordingDot: View {
    @State private var pulsing = false
    var body: some View {
        Circle().fill(.red).frame(width: 10, height: 10)
            .opacity(pulsing ? 0.35 : 1).scaleEffect(pulsing ? 0.8 : 1)
            .onAppear {
                withAnimation(.easeInOut(duration: 0.8).repeatForever(autoreverses: true)) { pulsing = true }
            }
    }
}

// UI-side copy helpers (data layer rows are immutable; the UI patches
// exactly one field after a POST verdict lands).

extension WireChatMessage {
    /// POST /transcribe verdict → patched river row (store uses
    /// updateTranscription(messageId:transcript:transcribedAt:)).
    func withTranscript(_ text: String, transcribedAt stamp: String?) -> WireChatMessage {
        WireChatMessage(
            id: id,
            conversationId: conversationId,
            senderId: senderId,
            content: content,
            kind: kind,
            createdAt: createdAt,
            editedAt: editedAt,
            deletedAt: deletedAt,
            sender: sender,
            reactions: reactions,
            replyTo: replyTo,
            parentId: parentId,
            imagePath: imagePath,
            audioPath: audioPath,
            durationMs: durationMs,
            filePath: filePath,
            fileName: fileName,
            fileSize: fileSize,
            pinnedAt: pinnedAt,
            viewOnce: viewOnce,
            anon: anon,
            anonAlias: anonAlias,
            viewedAt: viewedAt,
            viewedBy: viewedBy,
            transcript: text,
            transcribedAt: stamp ?? transcribedAt,
            topicId: topicId,
            linkUrl: linkUrl,
            linkPreview: linkPreview,
            poll: poll
        )
    }

    /// POST /viewed burn stamp → patched river row (anti-replay: every
    /// render path keys off viewedAt).
    func withViewedAt(_ stamp: String) -> WireChatMessage {
        WireChatMessage(
            id: id,
            conversationId: conversationId,
            senderId: senderId,
            content: content,
            kind: kind,
            createdAt: createdAt,
            editedAt: editedAt,
            deletedAt: deletedAt,
            sender: sender,
            reactions: reactions,
            replyTo: replyTo,
            parentId: parentId,
            imagePath: imagePath,
            audioPath: audioPath,
            durationMs: durationMs,
            filePath: filePath,
            fileName: fileName,
            fileSize: fileSize,
            pinnedAt: pinnedAt,
            viewOnce: viewOnce,
            anon: anon,
            anonAlias: anonAlias,
            viewedAt: stamp,
            viewedBy: viewedBy,
            transcript: transcript,
            transcribedAt: transcribedAt,
            topicId: topicId,
            linkUrl: linkUrl,
            linkPreview: linkPreview,
            poll: poll
        )
    }
}
