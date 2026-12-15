import AVFoundation
import SwiftUI

/// User-triggered only. Never replace the app's audio session category during calls or recording.
@MainActor
private final class SoundWordPlayer: NSObject, ObservableObject, AVAudioPlayerDelegate {
    private static weak var active: SoundWordPlayer?
    @Published private(set) var index: Int?
    @Published private(set) var failure: String?
    private var audio: AVAudioPlayer?
    private var next: (() -> Void)?
    private var output: PulseProfilePlaybackLease?

    func stop() {
        if Self.active === self { Self.active = nil }
        audio?.delegate = nil
        audio?.stop()
        audio = nil
        index = nil
        next = nil
        output?.finish()
        output = nil
    }

    func interrupt(_ reason: String) {
        guard output != nil else { return }
        stop()
        failure = reason
    }

    func playhead(for word: Int) -> Double? {
        guard Self.active === self, index == word, let audio, audio.isPlaying, audio.duration > 0 else { return nil }
        return min(1, max(0, audio.currentTime / audio.duration))
    }

    func play(_ score: [SoundWordScore.Cue], at i: Int, sequence: Bool, expiry: Date?) {
        Self.active?.stop()
        guard score.indices.contains(i), (expiry ?? .distantFuture) > Date() else { return }
        failure = nil
        guard let lease = PulseProfilePlaybackLease.begin(onLoss: { [weak self] in self?.interrupt("Playback interrupted") })
        else { failure = "Audio is in use"; return }
        output = lease
        Self.active = self
        playCue(score, at: i, sequence: sequence, expiry: expiry)
    }

    private func playCue(_ score: [SoundWordScore.Cue], at i: Int, sequence: Bool, expiry: Date?) {
        guard Self.active === self, output?.active == true, score.indices.contains(i), (expiry ?? .distantFuture) > Date() else {
            stop()
            return
        }
        next = nil
        audio?.delegate = nil
        audio?.stop()
        audio = nil
        guard let url = Bundle.main.url(forResource: "soundword_" + score[i].clip, withExtension: "wav"),
              let player = try? AVAudioPlayer(contentsOf: url) else { stop(); failure = "Sound unavailable"; return }
        audio = player
        player.delegate = self
        guard player.play() else { stop(); failure = "Sound unavailable"; return }
        index = i
        if sequence && i + 1 < score.count {
            next = { [weak self] in self?.playCue(score, at: i + 1, sequence: true, expiry: expiry) }
        }
    }

    nonisolated func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            if flag, let resume = self.next { resume() }
            else {
                self.stop()
                if !flag { self.failure = "Sound unavailable" }
            }
        }
    }

    nonisolated func audioPlayerDecodeErrorDidOccur(_ player: AVAudioPlayer, error: Error?) {
        Task { @MainActor [weak self] in
            guard let self, self.audio === player else { return }
            self.stop()
            self.failure = "Sound unavailable"
        }
    }
}

struct SoundWordBubble: View {
    let content: String
    let expiresAt: String?
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.accessibilityReduceMotion) private var systemReduced
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @StateObject private var player = SoundWordPlayer()
    @State private var expired = false
    @State private var chosen = 0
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
            // A locally authored control, never a user-supplied URL.
            text[lo..<hi].link = URL(string: "soundword://play/\(i)")
        }
        script = text
    }

    private var selected: Int { player.index ?? chosen }
    private var canPlay: Bool { scenePhase == .active && !expired && (expiry ?? .distantFuture) > Date() }
    private var trackMoves: Bool { !systemReduced && !appReduced && intensity != .still && canPlay }

    private var highlighted: AttributedString {
        var text = script
        if score.indices.contains(selected),
           let lo = AttributedString.Index(score[selected].range.lowerBound, within: text),
           let hi = AttributedString.Index(score[selected].range.upperBound, within: text) {
            text[lo..<hi].backgroundColor = Color.primary.opacity(0.19)
        }
        return text
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if expired || !score.indices.contains(selected) || (expiry ?? .distantFuture) <= Date() {
                Text("SoundWord unavailable").font(.footnote)
            } else {
                Text(highlighted)
                    .tint(.primary)
                    .fixedSize(horizontal: false, vertical: true)
                    .environment(\.openURL, OpenURLAction { url in
                        guard canPlay, url.scheme == "soundword", url.host == "play",
                              let offset = Int(url.lastPathComponent), score.indices.contains(offset) else { return .discarded }
                        playWord(offset)
                        return .handled
                    })
                inkPanel
                Button {
                    if player.index != nil { player.stop() }
                    else if canPlay { player.play(score, at: 0, sequence: true, expiry: expiry) }
                } label: {
                    Label(player.failure.map { $0 + " · Tap to retry" } ??
                            (player.index == nil ? "Play every word" : "Stop playback"),
                          systemImage: player.index == nil ? "play.fill" : "stop.fill")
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
        .modifier(PulseProfileOutputProtection(stop: { player.interrupt("Playback interrupted or output changed") }))
        .onChange(of: player.index) { _, next in if let next { chosen = next } }
        .onChange(of: scenePhase) { _, phase in if phase != .active { player.stop() } }
        .onDisappear { player.stop() }
    }

    private var inkPanel: some View {
        let slot = selected
        let cue = score[slot]
        return VStack(alignment: .leading, spacing: 4) {
            Text("SOUNDWORD · " + cueTitle(cue.clip).uppercased()).font(.caption2.weight(.semibold)).tracking(1.2)
            TimelineView(.animation(minimumInterval: 1.0 / 30.0, paused: !trackMoves || player.index == nil)) { _ in
                inkStrip(clip: cue.clip, position: trackMoves ? player.playhead(for: slot) : nil)
            }
            HStack {
                step("Select previous word", icon: "chevron.left", to: slot - 1)
                VStack(spacing: 2) {
                    Text(String(content[cue.range])).font(.subheadline).lineLimit(1)
                    Text("\(slot + 1) of \(score.count)").font(.caption2)
                }.frame(maxWidth: .infinity).accessibilityElement(children: .combine)
                step("Select next word", icon: "chevron.right", to: slot + 1)
            }
            Button {
                playWord(slot)
            } label: {
                Text(player.index != nil ? "Replay this word" : "Play selected word")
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
                chosen = index
            }
        } label: {
            Image(systemName: icon).frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(!score.indices.contains(index))
        .opacity(score.indices.contains(index) ? 1 : 0.36)
        .accessibilityLabel(Text(description))
    }

    private func playWord(_ index: Int) {
        guard canPlay, score.indices.contains(index) else { return }
        chosen = index
        player.play(score, at: index, sequence: false, expiry: expiry)
    }

    private func cueTitle(_ clip: String) -> String {
        switch clip {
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
            }
        }.frame(height: 31).allowsHitTesting(false).accessibilityHidden(true)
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
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    @AppStorage(PulsePrefs.reducedMotionKey) private var appReduced = false
    @State private var launch: TimeInterval?
    @State private var pressedAt: TimeInterval?
    @State private var liftedAt: TimeInterval?
    @State private var strength: Double = 0
    @State private var orbit = 0
    @State private var retiredExpiry: String?
    private var inTime: Bool { (expiresAt == nil || retiredExpiry != expiresAt) && PulseRemediationLogic.isAlive(expiresAt) }
    private var still: Bool { systemReduced || appReduced || intensity == .still || scene != .active }
    private var duration: Double { intensity == .gentle ? 0.56 : 0.83 + 0.17 * strength }
    private var held: Bool { pressedAt != nil && liftedAt == nil && !still }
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
        Button {
            guard inTime, scene == .active else { return }
            let now = ProcessInfo.processInfo.systemUptime
            strength = !still && (liftedAt.map { now - $0 <= 0.18 } ?? true)
                ? pressedAt.map { min(1, max(0, ((liftedAt ?? now) - $0) / 0.52)) } ?? 0 : 0
            liftReset()
            orbit += 1
            launch = still ? nil : now
        } label: {
            ZStack {
                if launch != nil && !still && intensity == .standard && ink == .facet {
                    CinderFilm(cue: .impact).opacity(0.55 + strength * 0.36)
                        .rotationEffect(.degrees(Double(orbit % 5 - 2) * 8))
                        .id(orbit)
                }
                TimelineView(.animation(paused: still || (launch == nil && !held))) { _ in
                    let now = ProcessInfo.processInfo.systemUptime
                    let t = min(1, max(0, launch.map { (now - $0) / duration } ?? 1))
                    let charge = held ? min(1, max(0, (now - (pressedAt ?? now)) / 0.52)) : 0
                    let printed = still && !orbit.isMultiple(of: 2)
                    ZStack {
                        let glow = held ? charge : strength * (1 - t)
                        if !still && intensity == .standard && !raised && contrast != .increased && glow > 0 {
                            PressroomMaterial(cell: chargeCell, light: 0.84 * glow) { EmptyView() }
                                .frame(width: 57 + glow * 24, height: 57 + glow * 24)
                        }
                        if t < 1 || charge > 0 || printed {
                            nativeSparks(progress: printed ? 0.65 : t, charge: charge, printed: printed)
                        }
                        Text(emoji).font(.system(size: 40))
                            .scaleEffect(1 + 0.15 * sin(3 * .pi * t) * (1 - t) + 0.12 * charge)
                    }
                }
                VStack {
                    Spacer()
                    Text(still ? (orbit.isMultiple(of: 2) ? "Show burst" : "Burst shown") : "Tap or hold, then release")
                        .font(.caption2)
                }
            }
            .frame(width: 148, height: 122)
            .contentShape(Rectangle())
        }
        .buttonStyle(EmojiChargeButton { down in
            guard !still else { return }
            let now = ProcessInfo.processInfo.systemUptime
            if down { pressedAt = now; liftedAt = nil }
            else if pressedAt != nil { liftedAt = now }
        })
        .accessibilityLabel("Burst emoji \(emoji)")
        .accessibilityHint(still ? "Shows a still version" : "Activate for a burst")
        .task(id: orbit) {
            guard launch != nil else { return }
            do { try await Task.sleep(for: .seconds(duration)) } catch { return }
            launch = nil
        }
        .onChange(of: still) { _, value in if value { clear() } }
        .onChange(of: intensity) { _, _ in clear() }
        .onChange(of: emoji) { _, _ in clear() }
        .onDisappear { clear() }
    }

    private var chargeCell: Double {
        switch ink {
        case .petal: PressroomCells.petal
        case .current: PressroomCells.current
        case .facet: PressroomCells.facet
        }
    }

    private func liftReset() { pressedAt = nil; liftedAt = nil }
    private func clear() { launch = nil; liftReset(); orbit = 0; strength = 0 }

    private func nativeSparks(progress t: Double, charge: Double, printed: Bool) -> some View {
        Canvas { context, size in
            let origin = CGPoint(x: size.width * 0.5, y: size.height * 0.46)
            let style = ink
            if charge > 0 {
                let radius = 22 + charge * 10
                let circle = CGRect(x: origin.x - radius, y: origin.y - radius, width: radius * 2, height: radius * 2)
                context.stroke(Path(ellipseIn: circle), with: .color(style.depth.opacity(0.25)), lineWidth: 1)
                var arc = Path()
                arc.addArc(center: origin, radius: radius, startAngle: .degrees(-90),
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
                let tip = CGPoint(x: origin.x + u.dx * span,
                                  y: origin.y + u.dy * span * 0.72 + size.height * 0.035 * t * t)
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
