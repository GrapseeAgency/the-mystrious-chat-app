import AVFoundation
import SwiftUI

/// A live room or thread opts in with its own visible presentation. Drafts
/// instead carry the existing account + exact-revision review closure.
struct SoundWordPlaybackScope {
    let allowsControls: Bool
    let stillCurrent: @MainActor () -> Bool
}

private struct SoundWordPlaybackScopeKey: EnvironmentKey {
    static let defaultValue: SoundWordPlaybackScope? = nil
}

extension EnvironmentValues {
    var soundWordPlaybackScope: SoundWordPlaybackScope? {
        get { self[SoundWordPlaybackScopeKey.self] }
        set { self[SoundWordPlaybackScopeKey.self] = newValue }
    }
}

private struct SoundWordRequest: Equatable {
    let at: Int
    let sequence: Bool
    var from: Double = 0
}

private struct SoundWordFailure: Equatable {
    let reason: String
    let exact: SoundWordRequest
    var retryLabel: String { exact.sequence ? "Retry all words" : "Retry this word" }
}

/// User-triggered only. Never replace the app's audio session category during calls or recording.
@MainActor
private final class SoundWordPlayer: NSObject, ObservableObject, AVAudioPlayerDelegate {
    private static weak var active: SoundWordPlayer?
    @Published private(set) var index: Int?
    @Published private(set) var failure: SoundWordFailure?
    private var request: SoundWordRequest?
    private var audio: AVAudioPlayer?
    private var next: (() -> Void)?
    private var output: PulseProfilePlaybackLease?
    private var visibilityWatch: Task<Void, Never>?

    func stop() {
        if Self.active === self { Self.active = nil }
        visibilityWatch?.cancel()
        visibilityWatch = nil
        audio?.delegate = nil
        audio?.stop()
        audio = nil
        index = nil
        next = nil
        request = nil
        failure = nil
        output?.finish()
        output = nil
    }

    private func fail(_ reason: String) {
        let exact = request
        stop()
        if let exact { failure = SoundWordFailure(reason: reason, exact: exact) }
    }

    func interrupt(_ reason: String) {
        guard output != nil else { return }
        fail(reason)
    }

    func playhead(for word: Int) -> Double? {
        guard Self.active === self, index == word, let audio, audio.isPlaying, audio.duration > 0 else { return nil }
        return min(1, max(0, audio.currentTime / audio.duration))
    }

    func play(_ score: [SoundWordScore.Cue], exact: SoundWordRequest, expiry: Date?,
              ownsPlayback: @escaping @MainActor () -> Bool) {
        guard ownsPlayback(), score.indices.contains(exact.at), (expiry ?? .distantFuture) > Date() else { return }
        Self.active?.stop()
        request = exact
        failure = nil
        // Never change the shared session category or force other apps to stop.
        guard !AVAudioSession.sharedInstance().isOtherAudioPlaying else { fail("Other audio is playing"); return }
        guard let lease = PulseProfilePlaybackLease.begin(onLoss: { [weak self] in self?.interrupt("Playback interrupted") })
        else { fail("Audio is in use"); return }
        output = lease
        Self.active = self
        playCue(score, at: exact.at, sequence: exact.sequence, expiry: expiry,
                from: exact.from, ownsPlayback: ownsPlayback)
        guard Self.active === self else { return }
        // Native covers can leave SwiftUI's underlying view mounted. Recheck
        // ownership while a real cue is sounding, not just between words.
        visibilityWatch = Task { @MainActor [weak self] in
            while !Task.isCancelled {
                do { try await Task.sleep(for: .milliseconds(50)) } catch { return }
                guard !Task.isCancelled, let self, self.output === lease else { return }
                guard ownsPlayback(), (expiry ?? .distantFuture) > Date() else { self.stop(); return }
                if AVAudioSession.sharedInstance().isOtherAudioPlaying { self.interrupt("Other audio started"); return }
            }
        }
    }

    private func playCue(_ score: [SoundWordScore.Cue], at i: Int, sequence: Bool, expiry: Date?,
                         from: Double = 0, ownsPlayback: @escaping @MainActor () -> Bool) {
        guard Self.active === self, output?.active == true, ownsPlayback(),
              score.indices.contains(i), (expiry ?? .distantFuture) > Date() else {
            stop()
            return
        }
        next = nil
        audio?.delegate = nil
        audio?.stop()
        audio = nil
        guard let url = Bundle.main.url(forResource: "soundword_" + score[i].clip, withExtension: "wav"),
              let player = try? AVAudioPlayer(contentsOf: url) else { fail("Sound unavailable"); return }
        audio = player
        player.delegate = self
        player.currentTime = min(0.95, max(0, from)) * player.duration
        guard player.play() else { fail("Sound unavailable"); return }
        index = i
        if sequence && i + 1 < score.count {
            next = { [weak self] in
                self?.playCue(score, at: i + 1, sequence: true, expiry: expiry, ownsPlayback: ownsPlayback)
            }
        }
    }

    nonisolated func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            if flag, let resume = self.next { resume() }
            else if flag { self.stop() }
            else { self.fail("Sound unavailable") }
        }
    }

    nonisolated func audioPlayerDecodeErrorDidOccur(_ player: AVAudioPlayer, error: Error?) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            self.fail("Sound unavailable")
        }
    }
}

@MainActor
struct SoundWordBubble: View {
    let content: String
    let expiresAt: String?
    let allowWordTones: Bool
    let draftPreview: Bool
    let ownsPlayback: (@MainActor () -> Bool)?
    @Environment(\.soundWordPlaybackScope) private var presentation
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @StateObject private var player = SoundWordPlayer()
    @State private var expired = false
    @State private var chosen = 0
    @State private var seek = 0.0
    @State private var useTones = false
    private let foley: [SoundWordScore.Cue]
    private let original: [SoundWordScore.Cue]
    private let foleyScript: AttributedString
    private let toneScript: AttributedString
    private let expiry: Date?

    init(content: String, expiresAt: String?, allowWordTones: Bool = true, draftPreview: Bool = false,
         ownsPlayback: (@MainActor () -> Bool)? = nil) {
        self.content = content
        self.expiresAt = expiresAt
        self.allowWordTones = allowWordTones
        self.draftPreview = draftPreview
        self.ownsPlayback = ownsPlayback
        expiry = expiresAt.map { PulseFormat.date($0) ?? .distantPast }
        let matching = SoundWordScore.foleyScore(content)
        let historical = allowWordTones ? SoundWordScore.score(content) : []
        foley = matching
        original = historical
        foleyScript = draftPreview ? AttributedString("") : Self.makeScript(content, matching, track: "sounds")
        toneScript = historical.isEmpty ? AttributedString("") : Self.makeScript(content, historical, track: "tones")
    }

    private static func makeScript(_ content: String, _ cues: [SoundWordScore.Cue], track: String) -> AttributedString {
        var text = AttributedString(content)
        for (i, cue) in cues.enumerated() {
            guard let lo = AttributedString.Index(cue.range.lowerBound, within: text),
                  let hi = AttributedString.Index(cue.range.upperBound, within: text) else { continue }
            // Only local cue ranges are links; a late action for the other track cannot select a different word.
            text[lo..<hi].link = URL(string: "soundword://\(track)/\(i)")
        }
        return text
    }

    private var isToneTrack: Bool { useTones && allowWordTones }
    private var score: [SoundWordScore.Cue] { isToneTrack ? original : foley }
    private var track: String { isToneTrack ? "tones" : "sounds" }
    private var maySwitch: Bool { allowWordTones && !original.isEmpty && (isToneTrack || original != foley) }
    private var selected: Int { min(max(0, player.index ?? chosen), max(0, score.count - 1)) }
    private var canPlay: Bool {
        scenePhase == .active && !expired && (expiry ?? .distantFuture) > Date() &&
            (ownsPlayback?() ?? presentation?.allowsControls ?? false)
    }
    private var trackMoves: Bool { !systemReduced && !appReduced && intensity != .still && canPlay }

    private var highlighted: AttributedString {
        var text = isToneTrack ? toneScript : foleyScript
        if score.indices.contains(selected),
           let lo = AttributedString.Index(score[selected].range.lowerBound, within: text),
           let hi = AttributedString.Index(score[selected].range.upperBound, within: text) {
            text[lo..<hi].backgroundColor = Color.primary.opacity(0.19)
        }
        return text
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if expired || (expiry ?? .distantFuture) <= Date() {
                Text("SoundWord unavailable").font(.footnote)
            } else if draftPreview {
                draftTransport
            } else {
                Text(canPlay ? highlighted : AttributedString(content))
                    .tint(.primary)
                    .fixedSize(horizontal: false, vertical: true)
                    .environment(\.openURL, OpenURLAction { url in
                        guard canPlay, url.scheme == "soundword", url.host == track,
                              let offset = Int(url.lastPathComponent), score.indices.contains(offset) else { return .discarded }
                        playWord(offset)
                        return .handled
                    })
                if score.isEmpty {
                    Text("No matching sounds in this message.").font(.caption).foregroundStyle(.secondary)
                } else {
                    inkPanel
                    sequenceButton
                }
                if maySwitch {
                    Button {
                        guard canPlay else { return }
                        player.stop()
                        chosen = 0
                        seek = 0
                        useTones.toggle()
                    } label: {
                        Text(isToneTrack ? "Use matching sounds" : "Use original word tones")
                            .font(.caption).frame(minHeight: 44)
                    }
                    .buttonStyle(.plain)
                    .foregroundStyle(.secondary)
                    .accessibilityHint(isToneTrack ? "Words without a matching sound stay quiet." :
                                       "Adds a tone to words without a matching sound.")
                }
            }
        }
        .task(id: expiry) {
            expired = (expiry ?? .distantFuture) <= Date()
            guard let expiry else { return }
            while !Task.isCancelled, expiry > Date() {
                do { try await Task.sleep(for: .seconds(min(3600, max(0, expiry.timeIntervalSinceNow)))) }
                catch { return }
            }
            if !Task.isCancelled { expired = true; player.stop() }
        }
        .modifier(PulseProfileOutputProtection(stop: { player.interrupt("Playback interrupted or output changed") }))
        .onChange(of: player.index) { _, next in if let next { chosen = next } }
        .onChange(of: canPlay) { _, permitted in if !permitted { player.stop(); seek = 0 } }
        .onChange(of: content) { _, _ in player.stop(); chosen = 0; seek = 0; useTones = false }
        .onChange(of: expiry) { _, _ in player.stop(); chosen = 0; seek = 0 }
        .onDisappear { player.stop() }
    }

    // Keep preview small enough to leave the editor, keyboard and Send within reach.
    // No audio is attached; the ordinary signed message still carries the exact text.
    @ViewBuilder private var draftTransport: some View {
        if score.isEmpty {
            Text("No matching sounds yet. Try sea, rain or পাখি.").font(.caption).foregroundStyle(.secondary)
        } else {
            let playing = player.index != nil
            let slot = playing ? selected : 0
            let cue = score[slot]
            let retry = player.failure
            let prompt = score.count == 1 ? "Preview · " + cueTitle(cue.clip) : "Preview \(score.count) sounds"
            Button {
                if playing { player.stop() }
                else if player.failure == retry, player.index == nil {
                    present(retry?.exact ?? SoundWordRequest(at: 0, sequence: true))
                }
            } label: {
                HStack(spacing: 8) {
                    Label(playing ? "Stop · " + cueTitle(cue.clip) : (retry.map { $0.reason + " · Retry" } ?? prompt),
                          systemImage: playing ? "stop.fill" : "play.fill")
                        .font(.caption.weight(.semibold))
                    Spacer(minLength: 4)
                    TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: !trackMoves || !playing)) { _ in
                        inkStrip(clip: cue.clip, position: trackMoves ? player.playhead(for: slot) : nil)
                    }
                    .frame(width: 76, height: 30).accessibilityHidden(true)
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .disabled(!canPlay)
            .accessibilityHint("Local sound preview. Does not send your draft.")
        }
    }

    private var sequenceButton: some View {
        let retry = player.failure
        let playing = player.index != nil
        let playLabel = isToneTrack ? "Play every word" : "Play matching sounds"
        return Button {
            if playing { player.stop() }
            else if player.failure == retry, player.index == nil {
                present(retry?.exact ?? SoundWordRequest(at: 0, sequence: true))
            }
        } label: {
            Label(retry.map { $0.reason + " · " +
                    ($0.exact.sequence && !isToneTrack ? "Retry matching sounds" : $0.retryLabel) } ??
                    (playing ? "Stop playback" : playLabel),
                  systemImage: playing ? "stop.fill" : "play.fill")
            .font(.caption.weight(.semibold))
            .frame(minHeight: 44)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(!canPlay)
    }

    private var inkPanel: some View {
        let slot = selected
        let cue = score[slot]
        return VStack(alignment: .leading, spacing: 4) {
            Text("SOUNDWORD · " + cueTitle(cue.clip).uppercased()).font(.caption2.weight(.semibold)).tracking(1.2)
            GeometryReader { space in
                TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: !trackMoves || player.index == nil)) { _ in
                    inkStrip(clip: cue.clip, position: trackMoves ? player.playhead(for: slot) : nil)
                }
                .contentShape(Rectangle())
                .simultaneousGesture(DragGesture(minimumDistance: 10)
                    .onChanged { value in
                        guard abs(value.translation.width) > 1.2 * abs(value.translation.height) else { return }
                        seekPoint(from: value.location.x, width: space.size.width, word: slot)
                    })
                .simultaneousGesture(SpatialTapGesture().onEnded { value in
                    seekPoint(from: value.location.x, width: space.size.width, word: slot)
                })
                .accessibilityElement(children: .ignore)
                .accessibilityLabel("Choose start position for this word")
                .accessibilityValue(seek > 0.01 ? "\(Int(seek * 100)) percent. Silent until play." : "Start of word")
                .accessibilityAdjustableAction { movement in
                    switch movement {
                    case .increment: selectStart(seek + 0.1, word: slot)
                    case .decrement: selectStart(seek - 0.1, word: slot)
                    @unknown default: break
                    }
                }
            }.frame(height: 46)
            Text(seek > 0.01 && player.index == nil ? "Start at \(Int(seek * 100))% · silent until Play" :
                    "Slide the sound strip to choose where this word starts")
                .font(.caption2)

            HStack {
                step(isToneTrack ? "Select previous word" : "Select previous match", icon: "chevron.left", to: slot - 1)
                VStack(spacing: 2) {
                    Text(String(content[cue.range])).font(.subheadline).lineLimit(1)
                    Text("\(slot + 1) of \(score.count) \(isToneTrack ? "words" : "sounds")").font(.caption2)
                }.frame(maxWidth: .infinity).accessibilityElement(children: .combine)
                step(isToneTrack ? "Select next word" : "Select next match", icon: "chevron.right", to: slot + 1)
            }
            Button {
                playWord(slot, from: player.index == nil ? seek : 0)
            } label: {
                Text(player.index != nil ? "Replay this word" : seek > 0.01 ? "Play from this point" : "Play selected word")
                    .font(.caption.weight(.semibold))
                    .frame(maxWidth: .infinity, minHeight: 44)
                    .contentShape(Rectangle())
            }.buttonStyle(.plain)
        }
        .padding(.horizontal, 9).padding(.vertical, 5)
        .background(.primary.opacity(0.048), in: RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(.primary.opacity(0.21)).allowsHitTesting(false))
    }

    private func step(_ description: String, icon: String, to index: Int) -> some View {
        Button {
            if canPlay, score.indices.contains(index) {
                player.stop()
                chosen = index; seek = 0
            }
        } label: {
            Image(systemName: icon).frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(!score.indices.contains(index))
        .opacity(score.indices.contains(index) ? 1 : 0.36)
        .accessibilityLabel(Text(description))
    }

    private func seekPoint(from x: CGFloat, width: CGFloat, word: Int) {
        guard width > 8 else { return }
        selectStart(Double((x - 4) / (width - 8)), word: word)
    }

    private func selectStart(_ point: Double, word: Int) {
        guard canPlay, score.indices.contains(word), point.isFinite else { return }
        if player.index != nil || player.failure != nil { player.stop() }
        chosen = word
        seek = min(0.95, max(0, point))
    }

    private func playWord(_ index: Int, from: Double = 0) {
        present(SoundWordRequest(at: index, sequence: false, from: from))
    }

    private func present(_ exact: SoundWordRequest) {
        guard canPlay, score.indices.contains(exact.at) else { return }
        chosen = exact.at
        seek = exact.from
        guard let isCurrent = ownsPlayback ?? presentation?.stillCurrent else { return }
        player.play(score, exact: exact, expiry: expiry, ownsPlayback: isCurrent)
    }

    private func cueTitle(_ clip: String) -> String {
        let kind = clip.hasPrefix("foley_") ? String(clip.dropFirst("foley_".count)) : clip
        switch kind {
        case "sea": return "Sea"
        case "rain": return "Rain"
        case "wind": return "Wind"
        case "bird": return "Birdsong"
        case "heart": return "Heartbeat"
        case "bell": return "Bell"
        case "ember": return "Fire crackle"
        case "thunder": return "Thunder"
        case "steps": return "Footsteps"
        case "glass": return "Glass chime"
        default: return "Soft tone"
        }
    }

    private func inkStrip(clip: String, position: Double?) -> some View {
        Canvas { context, size in
            guard let envelope = SoundWordEnvelopes.byClip[clip], size.width > 8 else { return }
            let brightness = SoundWordEnvelopes.brightness[clip]
            let y = size.height * 0.56
            let span = size.width - 8
            let step = span / CGFloat(envelope.count)
            var line = Path()
            line.move(to: CGPoint(x: 4, y: y))
            line.addLine(to: CGPoint(x: size.width - 4, y: y))
            context.stroke(line, with: .color(.primary.opacity(0.21)), lineWidth: 1)
            for (i, level) in envelope.enumerated() {
                let amount = (Double(i) + 0.5) / Double(envelope.count)
                let x = 4 + span * CGFloat(amount)
                let amplitude = size.height * (0.08 + 0.31 * CGFloat(level))
                let lit = position.map { amount <= $0 } == true
                let fraction = min(1, max(0, brightness?[i] ?? 0))
                let ink: Color = lit ? Color(red: 0.94 - 0.40 * fraction, green: 0.64 + 0.19 * fraction,
                                             blue: 0.42 + 0.47 * fraction) :
                    .primary.opacity(position == nil ? 0.64 : 0.33)
                var mark = Path()
                mark.move(to: CGPoint(x: x, y: y - amplitude))
                mark.addLine(to: CGPoint(x: x, y: y + amplitude * 0.62))
                context.stroke(mark, with: .color(ink), style: StrokeStyle(lineWidth: min(2.2, step * 0.58), lineCap: .round))
            }
            if let position {
                let x = 4 + span * CGFloat(position)
                context.fill(Path(ellipseIn: CGRect(x: x - 2.2, y: y - 2.2, width: 4.4, height: 4.4)),
                             with: .color(Color(red: 1.0, green: 0.82, blue: 0.63)))
            } else if seek > 0.01 {
                let x = 4 + span * CGFloat(seek)
                var mark = Path()
                mark.move(to: CGPoint(x:x,y:size.height*0.12))
                mark.addLine(to: CGPoint(x:x,y:size.height*0.87))
                context.stroke(mark, with: .color(.primary.opacity(0.84)), style: StrokeStyle(lineWidth: 1.4, lineCap: .round))
            }
        }.accessibilityHidden(true)
    }
}

private struct EmojiChargeButton: ButtonStyle {
    let report: (Bool) -> Void
    func makeBody(configuration: Configuration) -> some View {
        configuration.label.onChange(of: configuration.isPressed) { _, down in report(down) }
    }
}

struct ExplosiveEmojiBubble: View {
    private enum BurstInk: Equatable {
        case petal, current, facet

        var light: Color {
            switch self {
            case .petal: Color(red: 1, green: 0.80, blue: 0.87)
            case .current: Color(red: 0.72, green: 0.95, blue: 1)
            case .facet: Color(red: 1, green: 0.87, blue: 0.61)
            }
        }
        var depth: Color {
            switch self {
            case .petal: Color(red: 0.82, green: 0.46, blue: 0.63)
            case .current: Color(red: 0.41, green: 0.73, blue: 0.92)
            case .facet: Color(red: 0.87, green: 0.56, blue: 0.33)
            }
        }
    }
    let emoji: String
    let expiresAt: String?
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var scene
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var launch: TimeInterval?
    @GestureState private var dragDown = false
    @State private var pulled = false
    @State private var pullVisit: UUID?
    @State private var pullStart: TimeInterval?
    @State private var touch: TouchKinetics?
    @State private var drift = CGSize.zero
    @State private var returnDrift: ContactReturn?
    @State private var ignoreTapUntil: TimeInterval = 0
    @State private var origin = CGPoint(x: 0.50, y: 0.46)
    @State private var toss = CGSize.zero
    @State private var pressedAt: TimeInterval?
    @State private var liftedAt: TimeInterval?
    @State private var strength: Double = 0
    @State private var orbit = 0
    @State private var retiredExpiry: String?
    private var inTime: Bool { (expiresAt == nil || retiredExpiry != expiresAt) && PulseRemediationLogic.isAlive(expiresAt) }
    private var still: Bool { systemReduced || appReduced || intensity == .still || scene != .active }
    private var duration: Double { intensity == .gentle ? 0.56 : 0.83 + 0.17 * strength }
    private var held: Bool { !still && (pulled || pressedAt != nil && liftedAt == nil) }
    private var ink: BurstInk {
        switch emoji {
        case "❤️", "😍", "🌸", "🫶": .petal
        case "🌊", "🥹", "💫": .current
        default: .facet
        }
    }

    var body: some View {
        Group {
            if inTime { burst }
            else { Text("Explosive emoji unavailable").font(.caption) }
        }
        .task(id: "\(expiresAt ?? ""):\(scene == .active)") {
            guard scene == .active, let deadline = PulseRemediationLogic.expiryEpoch(expiresAt) else { return }
            while !Task.isCancelled {
                let remaining = deadline - Date().timeIntervalSince1970
                if remaining <= 0 { retiredExpiry = expiresAt; clear(); return }
                do { try await Task.sleep(for: .seconds(min(remaining, 60))) } catch { return }
            }
        }
    }
    private var burst: some View {
        burstControl
        .accessibilityLabel("Burst emoji \(emoji)")
        .accessibilityHint(still ? "Shows a still version" : "Activate for a burst")
        .task(id: orbit) {
            guard launch != nil else { return }
            do { try await Task.sleep(for: .seconds(duration)) } catch { return }
            launch = nil
        }
        .task(id: returnDrift?.id) {
            guard let selected = returnDrift else { return }
            do { try await Task.sleep(for: .seconds(0.4)) } catch { return }
            if selected.id == returnDrift?.id { returnDrift = nil }
        }
        .onChange(of: dragDown) { _, active in
            if !active, let visit = pullVisit {
                Task { @MainActor in
                    await Task.yield()
                    if pullVisit == visit && pulled && !dragDown {
                        endPull(at: ProcessInfo.processInfo.systemUptime, speed: .zero)
                    }
                }
            }
        }
        .onChange(of: still) { _, value in if value { clear() } }
        .onChange(of: intensity) { _, _ in clear() }
        .onChange(of: emoji) { _, _ in clear() }
        .onDisappear { clear() }
    }

    private var burstControl: some View {
        Button(action: tapBurst) { burstLabel }
            .buttonStyle(EmojiChargeButton { updatePress($0) })
            .simultaneousGesture(pullGesture, including: still ? .subviews : .all)
    }

    private var burstLabel: some View {
        ZStack {
            burstTimeline
            VStack {
                Spacer()
                Text(still ? (orbit.isMultiple(of: 2) ? "Show burst" : "Burst shown") : "Pull sideways or tap")
                    .font(.caption2)
            }
        }
        .frame(width: 148, height: 122)
        .contentShape(Rectangle())
    }

    private var burstTimeline: some View {
        let interval: TimeInterval = intensity == .gentle ? 1.0 / 30 : 1.0 / 60
        let paused = still || (launch == nil && !held && returnDrift == nil)
        return TimelineView(.animation(minimumInterval: interval, paused: paused)) { _ in
            burstFrame(at: ProcessInfo.processInfo.systemUptime)
        }
    }

    private func burstFrame(at now: TimeInterval) -> some View {
        let t: Double = min(1, max(0, launch.map { (now - $0) / duration } ?? 1))
        let charge: Double = held ? min(1, max(0, (now - (pullStart ?? pressedAt ?? now)) / 0.52)) : 0
        let printed = still && !orbit.isMultiple(of: 2)
        let position: CGSize = pulled ? drift : returnDrift?.displacement(at: now) ?? .zero
        let ripple: Double = 0.15 * sin(3 * Double.pi * t) * (1 - t)
        let scale = CGFloat(1 + ripple + 0.12 * charge)
        let rotation = Double(min(9, max(-9, position.width / 3.6)))
        return ZStack {
            if t < 1 || charge > 0 || printed {
                nativeSparks(progress: printed ? 0.65 : t, charge: charge, printed: printed, offset: position)
            }
            Text(emoji).font(.system(size: 40))
                .scaleEffect(scale)
                .rotationEffect(.degrees(rotation))
                .offset(position)
        }
    }

    private func tapBurst() {
        let now = ProcessInfo.processInfo.systemUptime
        guard now >= ignoreTapUntil && !pulled else { return }
        let press = liftedAt.map { now - $0 <= 0.18 } ?? true
        let hold: TimeInterval = press ? pressedAt.map { (liftedAt ?? now) - $0 } ?? 0 : 0
        startBurst(location: nil, speed: .zero, hold: hold)
    }

    private func updatePress(_ down: Bool) {
        guard !still, !pulled else { return }
        let now = ProcessInfo.processInfo.systemUptime
        if down { pressedAt = now; liftedAt = nil }
        else if pressedAt != nil { liftedAt = now }
    }

    private var pullGesture: some Gesture {
        DragGesture(minimumDistance: 10)
            .updating($dragDown) { _, active, _ in active = true }
            .onChanged { movePull($0) }
            .onEnded { finishPull($0) }
    }

    private func movePull(_ value: DragGesture.Value) {
        guard !still, inTime else { return }
        let translation = value.translation
        guard pulled || abs(translation.width) > 1.2 * abs(translation.height) else { return }
        let now = ProcessInfo.processInfo.systemUptime
        if !pulled {
            pulled = true; pullVisit = UUID(); pullStart = pressedAt ?? now; returnDrift = nil
            touch = TouchKinetics(point: value.startLocation, at: now - 0.016)
        }
        _ = touch?.move(value.location, at: now, limit: 148 * 14)
        let x: CGFloat = min(32, max(-32, translation.width * 0.30))
        let y: CGFloat = min(18, max(-18, translation.height * 0.24))
        drift = CGSize(width: x, height: y)
    }

    private func finishPull(_ value: DragGesture.Value) {
        guard pulled else { return }
        let now = ProcessInfo.processInfo.systemUptime
        let speed = touch?.released(at: now) ?? .zero
        if CGRect(x: 0, y: 0, width: 148, height: 122).contains(value.location) {
            startBurst(location: value.location, speed: speed, hold: now - (pullStart ?? now))
        }
        endPull(at: now, speed: speed)
    }

    private func startBurst(location: CGPoint?, speed: CGSize, hold: TimeInterval) {
        guard inTime && scene == .active else { return }
        origin = location.map { CGPoint(x:min(0.78,max(0.22,$0.x / 148)),
                                       y:min(0.70,max(0.24,$0.y / 122))) } ?? CGPoint(x: 0.50,y:0.46)
        toss = still ? .zero : CGSize(width:min(1,max(-1,speed.width / (148 * 3.2))),
                                     height:min(1,max(-1,speed.height / (148 * 3.2))))
        strength = still ? 0 : min(1,max(0,hold / 0.52 + 0.18 * Double(hypot(toss.width,toss.height))))
        pressedAt = nil; liftedAt = nil
        orbit += 1
        launch = still ? nil : ProcessInfo.processInfo.systemUptime
    }

    private func endPull(at now: TimeInterval, speed: CGSize) {
        ignoreTapUntil = now + 0.175
        if !still, hypot(drift.width,drift.height) > 1 {
            returnDrift = ContactReturn(from: drift, velocity: CGSize(width:speed.width*0.23,height:speed.height*0.23),
                                       started: now, rate: intensity == .gentle ? 24 : 17)
        }
        pulled = false; pullVisit = nil; touch = nil; drift = .zero; pullStart = nil; pressedAt = nil; liftedAt = nil
    }

    private func clear() {
        launch = nil; pressedAt = nil; liftedAt = nil; orbit = 0; strength = 0
        pulled = false; pullVisit = nil; pullStart = nil; touch = nil; drift = .zero; returnDrift = nil; toss = .zero; ignoreTapUntil = 0
    }

    private func nativeSparks(progress t: Double, charge: Double, printed: Bool, offset: CGSize) -> some View {
        Canvas { context, size in
            let raisedFrom = CGPoint(x:size.width*0.5, y:size.height*0.46)
            let center = CGPoint(x:raisedFrom.x + offset.width,y:raisedFrom.y + offset.height)
            let origin = CGPoint(x:size.width * self.origin.x, y:size.height * self.origin.y)
            let style = ink
            if charge > 0 {
                let radius = 22 + charge * 10
                if pulled && hypot(offset.width,offset.height) > 1 {
                    var tether = Path()
                    tether.move(to:raisedFrom)
                    tether.addQuadCurve(to:center,control:CGPoint(x:raisedFrom.x + 0.44 * offset.width,
                                                                  y:raisedFrom.y + 0.40 * offset.height + 5))
                    context.stroke(tether,with:.color(style.light.opacity(0.38 + 0.36 * charge)),
                                   style:StrokeStyle(lineWidth:1.2,lineCap:.round))
                }
                let circle = CGRect(x: center.x - radius, y: center.y - radius, width: radius * 2, height: radius * 2)
                context.stroke(Path(ellipseIn: circle), with: .color(style.depth.opacity(0.25)), lineWidth: 1)
                var arc = Path()
                arc.addArc(center: center, radius: radius, startAngle: .degrees(-90),
                           endAngle: .degrees(-90 + charge * 360), clockwise: false)
                context.stroke(arc, with: .color(style.light.opacity(0.85)), style: StrokeStyle(lineWidth: 1.7, lineCap: .round))
            }
            guard t < 1 else { return }
            let distance = (1 - pow(1 - t, 3)) * Double(min(size.width, size.height))
            let glow = printed ? 0.85 : max(0, sin(.pi * t))
            let gentle = intensity == .gentle || printed
            if !gentle {
                let radius = 16 + distance * (0.34 + 0.1 * strength)
                let disk = Path(ellipseIn: CGRect(x: origin.x - radius, y: origin.y - radius, width: radius * 2, height: radius * 2))
                let gradient = Gradient(colors: [style.depth.opacity(0.30 * glow), .clear])
                context.fill(disk, with: .radialGradient(gradient, center: origin, startRadius: 0, endRadius: radius))
            }
            for i in 0..<(gentle ? 5 : 9 + Int(strength * 4)) {
                let angle = Double(i) * 2.399963 + Double(orbit % 11) * 0.43
                let u = CGVector(dx: cos(angle), dy: sin(angle))
                let span = distance * (gentle ? 0.27 : 0.37 + 0.035 * Double(i % 4) + strength * 0.075)
                let thrust = printed ? 0 : distance * (0.29 + 0.09 * strength)
                let tip = CGPoint(x: origin.x + u.dx * span + toss.width * thrust,
                                  y: origin.y + u.dy * span * 0.72 + toss.height * thrust + size.height * 0.05 * t * t)
                let length = (4 + 5 * glow) * (1 + strength * 0.18)
                let width = length * (i.isMultiple(of: 2) ? 0.32 : 0.21)
                let base = CGPoint(x: tip.x - u.dx * length, y: tip.y - u.dy * length)
                func point(_ along: Double, _ across: Double) -> CGPoint {
                    CGPoint(x: base.x + u.dx * along - u.dy * across, y: base.y + u.dy * along + u.dx * across)
                }
                var mark = Path()
                mark.move(to: base)
                let lit = (i.isMultiple(of: 3) ? Color.primary : style.light).opacity(0.83 * glow)
                switch style {
                case .current:
                    mark.addQuadCurve(to: tip, control: point(length * 0.62, width * 2))
                    context.stroke(mark, with: .color(lit), style: StrokeStyle(lineWidth: 1.5, lineCap: .round))
                case .petal, .facet:
                    if style == .petal {
                        mark.addCurve(to: tip, control1: point(0, width), control2: point(length, width))
                        mark.addCurve(to: base, control1: point(length, -1.6 * width), control2: point(0, -width))
                    } else {
                        mark.addLine(to: point(length * 0.72, width))
                        mark.addLine(to: tip)
                        mark.addLine(to: point(length * 0.43, -width))
                    }
                    mark.closeSubpath()
                    context.fill(mark, with: .color(style.depth.opacity(0.64 * glow)))
                    var glint = Path()
                    glint.move(to: base); glint.addLine(to: tip)
                    context.stroke(glint, with: .color(lit), lineWidth: 0.85)
                }
            }
        }.allowsHitTesting(false).accessibilityHidden(true)
    }
}

enum ArmedInteraction: String {
    case explosive, magic, soundword, whisperline

    var title: String {
        switch self {
        case .explosive: return "Explosive letters"
        case .magic: return "Magic Gesture"
        case .soundword: return "SoundWord"
        case .whisperline: return "Whisperline"
        }
    }

    var recipientHint: String {
        switch self {
        case .explosive: return "They can drag the letters back together."
        case .magic: return "They can swipe, shake, blow, or tap to reveal."
        case .soundword: return "They can play the sounds that match your words."
        case .whisperline: return "A note for this private chat."
        }
    }

    var symbol: String {
        switch self {
        case .explosive: return "textformat.abc"
        case .magic: return "wand.and.stars"
        case .soundword: return "waveform"
        case .whisperline: return "bubble.left"
        }
    }
}
