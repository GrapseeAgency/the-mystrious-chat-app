import AVFoundation
import SwiftUI

/// User-triggered only. Never replace the app's audio session category during calls or recording.
@MainActor
private final class SoundWordPlayer: NSObject, ObservableObject, AVAudioPlayerDelegate {
    private static weak var active: SoundWordPlayer?
    @Published private(set) var index: Int?
    @Published private(set) var failed = false
    private var audio: AVAudioPlayer?
    private var next: (() -> Void)?

    func stop() {
        if Self.active === self { Self.active = nil }
        audio?.delegate = nil
        audio?.stop()
        audio = nil
        index = nil
        next = nil
    }

    func play(_ score: [SoundWordScore.Cue], at i: Int, sequence: Bool, expiry: Date?) {
        Self.active?.stop()
        guard score.indices.contains(i), (expiry ?? .distantFuture) > Date() else { return }
        failed = false
        Self.active = self
        guard let url = Bundle.main.url(forResource: "soundword_" + score[i].clip, withExtension: "wav"),
              let player = try? AVAudioPlayer(contentsOf: url) else { stop(); failed = true; return }
        audio = player
        player.delegate = self
        guard player.play() else { stop(); failed = true; return }
        index = i
        if sequence && i + 1 < score.count {
            next = { [weak self] in self?.play(score, at: i + 1, sequence: true, expiry: expiry) }
        }
    }

    nonisolated func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            let resume = self.next
            self.stop()
            if flag { resume?() } else { self.failed = true }
        }
    }

    nonisolated func audioPlayerDecodeErrorDidOccur(_ player: AVAudioPlayer, error: Error?) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            self.stop()
            self.failed = true
        }
    }
}

struct SoundWordBubble: View {
    let content: String
    let expiresAt: String?
    @Environment(\.scenePhase) private var scenePhase
    @StateObject private var player = SoundWordPlayer()
    @State private var expired = false
    private let score: [SoundWordScore.Cue]
    private let expiry: Date?
    private let script: AttributedString

    init(content: String, expiresAt: String?) {
        self.content = content
        self.expiresAt = expiresAt
        expiry = expiresAt.map { PulseFormat.date($0) ?? .distantPast }
        let cues = SoundWordScore.score(content)
        score = cues
        var text = AttributedString(content)
        for (i, cue) in cues.enumerated() {
            guard let lo = AttributedString.Index(cue.range.lowerBound, within: text),
                  let hi = AttributedString.Index(cue.range.upperBound, within: text) else { continue }
            // The link is a local control, not a user-supplied URL or recording.
            text[lo..<hi].link = URL(string: "soundword://play/\(i)")
        }
        script = text
    }

    private var highlighted: AttributedString {
        var text = script
        if let index = player.index, score.indices.contains(index),
           let lo = AttributedString.Index(score[index].range.lowerBound, within: text),
           let hi = AttributedString.Index(score[index].range.upperBound, within: text) {
            text[lo..<hi].backgroundColor = Color.primary.opacity(0.19)
        }
        return text
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            if expired || score.isEmpty || (expiry ?? .distantFuture) <= Date() {
                Text("SoundWord unavailable").font(.footnote)
            } else {
                Text(highlighted)
                    .tint(.primary)
                    .fixedSize(horizontal: false, vertical: true)
                    .environment(\.openURL, OpenURLAction { url in
                        guard scenePhase == .active, url.scheme == "soundword", url.host == "play",
                              let offset = Int(url.lastPathComponent), score.indices.contains(offset) else { return .discarded }
                        player.play(score, at: offset, sequence: false, expiry: expiry)
                        return .handled
                    })
                Button {
                    if player.index != nil { player.stop() }
                    else if scenePhase == .active { player.play(score, at: 0, sequence: true, expiry: expiry) }
                } label: {
                    Label(title: {
                        if player.failed { Text("Sound unavailable · Retry") }
                        else if let i = player.index { Text("Stop · \(i + 1) / \(score.count)") }
                        else { Text("SoundWord · Play or tap a word") }
                    }, icon: {
                        ZStack {
                            if let index = player.index {
                                CinderFilm(cue: .afterglow)
                                CinderReflection(amount: 0.3 + 0.16 * Double(index % 3), turn: Double(index % 7) * 16)
                            }
                            Image(systemName: player.index == nil ? "play.fill" : "stop.fill")
                        }.frame(width: 34, height: 34)
                    })
                    .font(.caption.weight(.semibold))
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
            }
        }
        .task(id: expiry) {
            guard let expiry else { return }
            while !Task.isCancelled, expiry > Date() {
                do { try await Task.sleep(for: .seconds(min(3600, max(0, expiry.timeIntervalSinceNow)))) }
                catch { return }
            }
            if !Task.isCancelled { expired = true; player.stop() }
        }
        .onReceive(NotificationCenter.default.publisher(for: AVAudioSession.interruptionNotification)) { _ in player.stop() }
        .onChange(of: scenePhase) { _, phase in if phase != .active { player.stop() } }
        .onDisappear { player.stop() }
    }
}

struct ExplosiveEmojiBubble: View {
    let emoji: String
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @Environment(\.scenePhase) private var scene
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var launch: TimeInterval?
    @State private var orbit = 0
    private var still: Bool { systemReduced || appReduced || intensity == .still || scene != .active }
    private var duration: Double { intensity == .gentle ? 0.56 : 0.87 }

    var body: some View {
        Button {
            orbit += 1
            launch = still ? nil : ProcessInfo.processInfo.systemUptime
        } label: {
            ZStack {
                if launch != nil && !still && intensity == .standard {
                    CinderFilm(cue: .impact)
                        .rotationEffect(.degrees(Double(orbit % 5 - 2) * 8))
                        .id(orbit)
                }
                TimelineView(.animation(paused: launch == nil || still)) { _ in
                    let t = min(1, max(0, launch.map { (ProcessInfo.processInfo.systemUptime - $0) / duration } ?? 1))
                    ZStack {
                        if t < 1 && !still {
                            nativeSparks(progress: t)
                        }
                        Text(emoji).font(.system(size: 40))
                            .scaleEffect(1 + 0.17 * sin(3 * .pi * t) * (1 - t))
                    }
                }
                VStack {
                    Spacer()
                    Text(still ? (orbit.isMultiple(of: 2) ? "Tap for ✨" : "✨  ✨  ✨") : "Tap to burst")
                        .font(.caption2)
                }
            }
            .frame(width: 148, height: 122)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Burst emoji \(emoji)")
        .task(id: orbit) {
            guard launch != nil else { return }
            do { try await Task.sleep(for: .seconds(duration)) } catch { return }
            launch = nil
        }
        .onChange(of: still) { _, value in if value { launch = nil } }
        .onChange(of: intensity) { _, _ in launch = nil }
        .onDisappear { launch = nil }
    }

    private func nativeSparks(progress t: Double) -> some View {
        Canvas { context, size in
            let origin = CGPoint(x: size.width * 0.5, y: size.height * 0.46)
            let distance = (1 - pow(1 - t, 3)) * Double(min(size.width, size.height))
            let glow = max(0, sin(.pi * t))
            let gentle = intensity == .gentle
            for i in 0..<(gentle ? 5 : 9) {
                let angle = Double(i) * 2.399963 + Double(orbit % 11) * 0.43
                let vector = CGVector(dx: cos(angle), dy: sin(angle) * 0.72)
                let span = distance * (gentle ? 0.23 : 0.32 + 0.045 * Double(i % 4))
                let tip = CGPoint(x: origin.x + vector.dx * span,
                                  y: origin.y + vector.dy * span + size.height * 0.05 * t * t)
                let length = 3 + 7 * glow
                var mark = Path()
                mark.move(to: CGPoint(x: tip.x - vector.dx * length, y: tip.y - vector.dy * length))
                mark.addLine(to: tip)
                let ink: Color = i.isMultiple(of: 3) ? .primary : Color(red: 0.95, green: 0.76, blue: 0.55)
                context.stroke(mark, with: .color(ink.opacity(0.68 * glow)),
                               style: StrokeStyle(lineWidth: i.isMultiple(of: 3) ? 1.8 : 1.15, lineCap: .round))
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
        case .soundword: return "They can play each word’s cue."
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
