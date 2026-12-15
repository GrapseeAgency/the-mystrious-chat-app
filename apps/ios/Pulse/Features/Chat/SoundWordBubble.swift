import AVFoundation
import SwiftUI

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

    func stop() {
        if Self.active === self { Self.active = nil }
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

    func play(_ score: [SoundWordScore.Cue], exact: SoundWordRequest, expiry: Date?) {
        guard score.indices.contains(exact.at), (expiry ?? .distantFuture) > Date() else { return }
        Self.active?.stop()
        request = exact
        failure = nil
        guard let lease = PulseProfilePlaybackLease.begin(onLoss: { [weak self] in self?.interrupt("Playback interrupted") })
        else { fail("Audio is in use"); return }
        output = lease
        Self.active = self
        playCue(score, at: exact.at, sequence: exact.sequence, expiry: expiry, from: exact.from)
    }

    private func playCue(_ score: [SoundWordScore.Cue], at i: Int, sequence: Bool, expiry: Date?, from: Double = 0) {
        guard Self.active === self, output?.active == true, score.indices.contains(i), (expiry ?? .distantFuture) > Date() else {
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
            next = { [weak self] in self?.playCue(score, at: i + 1, sequence: true, expiry: expiry) }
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
    @State private var seek = 0.0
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
                let retry = player.failure
                let playing = player.index != nil
                Button {
                    if playing { player.stop() }
                    else if player.failure == retry, player.index == nil {
                        present(retry?.exact ?? SoundWordRequest(at: 0, sequence: true))
                    }
                } label: {
                    Label(retry.map { $0.reason + " · " + $0.retryLabel } ??
                            (playing ? "Stop playback" : "Play every word"),
                          systemImage: playing ? "stop.fill" : "play.fill")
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
        .onChange(of: scenePhase) { _, phase in if phase != .active { player.stop(); seek = 0 } }
        .onDisappear { player.stop() }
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
                step("Select previous word", icon: "chevron.left", to: slot - 1)
                VStack(spacing: 2) {
                    Text(String(content[cue.range])).font(.subheadline).lineLimit(1)
                    Text("\(slot + 1) of \(score.count)").font(.caption2)
                }.frame(maxWidth: .infinity).accessibilityElement(children: .combine)
                step("Select next word", icon: "chevron.right", to: slot + 1)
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
        player.play(score, exact: exact, expiry: expiry)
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
        Button {
            let now = ProcessInfo.processInfo.systemUptime
            guard now >= ignoreTapUntil && !pulled else { return }
            let press = liftedAt.map { now - $0 <= 0.18 } ?? true
            startBurst(location: nil, speed: .zero, hold: press ? pressedAt.map { (liftedAt ?? now) - $0 } ?? 0 : 0)
        } label: {
            ZStack {
                TimelineView(.animation(minimumInterval: intensity == .gentle ? 1.0 / 30 : 1.0 / 60,
                                        paused: still || (launch == nil && !held && returnDrift == nil))) { _ in
                    let now = ProcessInfo.processInfo.systemUptime
                    let t = min(1, max(0, launch.map { (now - $0) / duration } ?? 1))
                    let charge = held ? min(1, max(0, (now - (pullStart ?? pressedAt ?? now)) / 0.52)) : 0
                    let printed = still && !orbit.isMultiple(of: 2)
                    let position = pulled ? drift : returnDrift?.displacement(at: now) ?? .zero
                    ZStack {
                        if t < 1 || charge > 0 || printed {
                            nativeSparks(progress: printed ? 0.65 : t, charge: charge, printed: printed, offset: position)
                        }
                        Text(emoji).font(.system(size: 40))
                            .scaleEffect(1 + 0.15 * sin(3 * .pi * t) * (1 - t) + 0.12 * charge)
                            .rotationEffect(.degrees(Double(min(9,max(-9,position.width / 3.6)))))
                            .offset(position)
                    }
                }
                VStack {
                    Spacer()
                    Text(still ? (orbit.isMultiple(of: 2) ? "Show burst" : "Burst shown") : "Pull sideways or tap")
                        .font(.caption2)
                }
            }
            .frame(width: 148, height: 122)
            .contentShape(Rectangle())
        }
        .buttonStyle(EmojiChargeButton { down in
            guard !still, !pulled else { return }
            let now = ProcessInfo.processInfo.systemUptime
            if down { pressedAt = now; liftedAt = nil }
            else if pressedAt != nil { liftedAt = now }
        })
        .simultaneousGesture(DragGesture(minimumDistance: 10)
            .updating($dragDown) { _, active, _ in active = true }
            .onChanged { value in
                guard !still, inTime else { return }
                let translation = value.translation
                guard pulled || abs(translation.width) > 1.2 * abs(translation.height) else { return }
                let now = ProcessInfo.processInfo.systemUptime
                if !pulled {
                    pulled = true; pullVisit = UUID(); pullStart = pressedAt ?? now; returnDrift = nil
                    touch = TouchKinetics(point: value.startLocation, at: now - 0.016)
                }
                _ = touch?.move(value.location, at: now, limit: 148 * 14)
                drift = CGSize(width:min(32,max(-32,translation.width * 0.30)),
                               height:min(18,max(-18,translation.height * 0.24)))
            }
            .onEnded { value in
                guard pulled else { return }
                let now = ProcessInfo.processInfo.systemUptime
                let speed = touch?.released(at: now) ?? .zero
                if CGRect(x:0,y:0,width:148,height:122).contains(value.location) {
                    startBurst(location: value.location, speed: speed, hold: now - (pullStart ?? now))
                }
                endPull(at: now, speed: speed)
            }, including: still ? .subviews : .all)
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
