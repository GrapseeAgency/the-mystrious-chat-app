import AVFoundation
import SwiftUI

/// Wave 2 voice notes (spec §1 rows 1/11/12/13/15) - everything behind the
/// composer's mic surface and the interactive voice bubble (D31 hold-to-
/// record since R1-W2E):
///   • `VoiceMath` - the pure duration/rounding contract (unit-tested) plus
///     the 10-minute auto-send ceiling.
///   • `VoiceRecorder` - hold-to-record AAC recorder → cache file
///     voice-<uuid>.m4a (44.1 kHz mono, metering on for the live waveform,
///     kind "audio" so /transcribe works - the web bug this mirrors is
///     sending kind text).
///   • `VoiceWaveform` - the exact web `voiceBars` LCG for the bubbles.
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
    func start() throws { try start(profileClip: false) }

    func startProfileClip() throws { try start(profileClip: true) }

    private func start(profileClip: Bool) throws {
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
        guard (profileClip ? recorder.record(forDuration: 15) : recorder.record()) else {
            throw VoiceRecorderError.startFailed
        }
        if profileClip {
            try? FileManager.default.setAttributes([.protectionKey: FileProtectionType.complete], ofItemAtPath: url.path)
        }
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
    func start(messageId: String, localURL: URL, rate: Float) -> Bool {
        stop()
        let player: any VoiceNotePlaying
        do { player = try makePlayer(localURL) }
        catch { return false }
        player.enableRate = true
        player.rate = rate
        guard player.prepareToPlay(), player.play() else { player.stop(); return false }
        self.player = player
        activeId = messageId
        state = PlaybackState(messageId: messageId, progress: 0, playing: true, rate: rate)
        startTicker()
        return true
    }

    func pause() {
        stopTicker()
        player?.pause()
        if let state {
            self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: false, rate: state.rate)
        }
    }

    @discardableResult
    func resume() -> Bool {
        guard let player, let state else { return false }
        let started = player.play()
        self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: started, rate: state.rate)
        if started { startTicker() } else { stopTicker() }
        return started
    }

    /// Mid-clip rate change (chip tap) - takes effect immediately on AVAudioPlayer.
    func setRate(_ rate: Float) {
        player?.rate = rate
        if let state {
            self.state = PlaybackState(messageId: state.messageId, progress: state.progress, playing: state.playing, rate: rate)
        }
    }

    /// Finished clip → replay from the top without re-downloading.
    @discardableResult
    func replay() -> Bool {
        guard let player, let activeId else { return false }
        player.currentTime = 0
        let started = player.play()
        state = PlaybackState(messageId: activeId, progress: 0, playing: started, rate: state?.rate ?? Self.defaultRate)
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
            state = PlaybackState(messageId: activeId, progress: 1, playing: false, rate: state?.rate ?? Self.defaultRate)
            stopTicker()
        } else {
            state = PlaybackState(messageId: activeId, progress: progress, playing: playing, rate: state?.rate ?? Self.defaultRate)
            if !playing { stopTicker() }
        }
    }

    deinit {
        ticker?.invalidate()
        player?.stop()
    }
}

/// The interactive voice bubble (room surface) - play/pause, deterministic
/// 26-bar waveform recolored by progress, duration, global rate chip, and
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

    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var incomingInk: Color {
        botanicalTheme.seasonalAppearance != nil ? PulseTheme.emberGlowTop : PulseTheme.emerald
    }
    private var playbackInk: Color { mine ? .white : incomingInk }
    private var controlFill: Color { playbackInk.opacity(mine ? 0.18 : 0.12) }

    private var isPlaying: Bool { playback?.playing == true }
    private var progress: Double { playback?.progress ?? 0 }

    // Deterministic web-parity bars (D31 - same algorithm as the web bubble,
    // chat-room.tsx:6232; per-process hashValue would change every launch).
    // The arithmetic is spelled out in typed locals - the inline version made
    // the Swift type-checker time out (CI r2, "unable to type-check in
    // reasonable time").
    private var bars: [CGFloat] {
        let raw: [Int] = VoiceWaveform.bars(for: message.id)
        let scaled: [CGFloat] = raw.map { (value: Int) -> CGFloat in
            let offset: Double = (Double(value) - 28.0) / 72.0
            return CGFloat(5.0 + offset * 15.0)
        }
        return scaled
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
                    Image(systemName: isPlaying ? "pause.fill" : "play.fill")
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(playbackInk)
                        .frame(width: 32, height: 32)
                        .background(Circle().fill(controlFill))
                        .frame(width: 44, height: 44)
                        .contentShape(Rectangle())
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(onPlayToggle == nil)
                .accessibilityLabel(isPlaying ? "Pause voice note" : "Play voice note")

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
            HStack(spacing: 2) {
                ForEach(0..<26, id: \.self) { index in
                    Capsule()
                        .fill(barColor(played: Double(index + 1) / 26.0 <= progress))
                        .frame(maxWidth: .infinity)
                        .frame(height: bars[index])
                }
            }
            .frame(maxWidth: 168, minHeight: 20)
            .accessibilityHidden(true)
            transcriptStrip
        }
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
    let onCancel: () -> Void

    var body: some View {
        HStack(spacing: 10) {
            Button {
                onCancel()
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .font(.system(size: 26))
                    .foregroundStyle(.secondary)
            }
            .buttonStyle(PulseButtonStyle())
            .disabled(sending)
            .accessibilityLabel("Discard recording")

            PulsingRedDot()

            Text(elapsedText)
                .font(.callout.monospacedDigit().weight(.semibold))
                .foregroundStyle(.primary)
                .frame(minWidth: 44, alignment: .leading)

            VoiceLiveWaveform(amplitudes: amplitudes)
                .frame(maxWidth: .infinity, alignment: .leading)

            if sending {
                ProgressView().controlSize(.small)
            } else if cancelArmed {
                Text("‹ Release to cancel")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.red)
            } else {
                Text("Release to send")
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

/// Red pulsing dot on the recording bar (Reduce Motion respected by the
/// plain opacity fallback - the dot is content signaling, like TypingDots).
struct PulsingRedDot: View {
    @State private var pulsing = false

    var body: some View {
        Circle()
            .fill(Color.red)
            .frame(width: 10, height: 10)
            .opacity(pulsing ? 0.35 : 1)
            .scaleEffect(pulsing ? 0.8 : 1)
            .onAppear {
                withAnimation(.easeInOut(duration: 0.8).repeatForever(autoreverses: true)) {
                    pulsing = true
                }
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
