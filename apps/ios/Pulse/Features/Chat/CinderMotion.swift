import ImageIO
import SwiftUI
import UIKit

enum CinderCue: String, Sendable, Hashable {
    case impact = "cinder-impact"
    case afterglow = "cinder-afterglow"

    var loops: Bool { self == .afterglow }
    var frames: Int { loops ? 30 : 20 }
}

// Immutable CGImages created in one decoder actor and handed to SwiftUI.
private struct CinderDeck: @unchecked Sendable {
    let images: [CGImage]
}

private actor CinderDeckCache {
    static let shared = CinderDeckCache()
    private var cached: [CinderCue: CinderDeck] = [:]

    func read(_ cue: CinderCue) -> CinderDeck? {
        if let cached = cached[cue] { return cached }
        guard let url = Bundle.main.url(forResource: cue.rawValue, withExtension: "apng"),
              let source = CGImageSourceCreateWithURL(url as CFURL, nil),
              CGImageSourceGetCount(source) == cue.frames else { return nil }
        var images = [CGImage]()
        for index in 0..<cue.frames {
            guard let frame = CGImageSourceCreateImageAtIndex(source, index, nil),
                  frame.width == 288, frame.height == 192 else { return nil }
            images.append(frame)
        }
        let deck = CinderDeck(images: images)
        cached[cue] = deck
        return deck
    }
}

private struct CinderMotionGate: DynamicProperty {
    @Environment(\.scenePhase) private var scene
    @Environment(\.accessibilityReduceMotion) private var systemQuiet
    @Environment(\.colorSchemeContrast) private var systemContrast
    @Environment(\.pulseRaisedContrast) private var moreContrast
    @Environment(\.pulseAnimationIntensity) private var intensity
    @AppStorage(PulsePrefs.reducedMotionKey) private var appQuiet = false

    var active: Bool {
        scene == .active && !systemQuiet && !appQuiet && !moreContrast &&
            systemContrast != .increased && intensity == .standard
    }
}

/// Alpha APNG is the local raster rear plate, never the interaction itself.
/// It leaves no player running when the carrier leaves the active scene.
struct CinderFilm: View {
    let cue: CinderCue
    private var gate = CinderMotionGate()
    @State private var deck: CinderDeck?
    @State private var started: TimeInterval?
    @State private var posterOnly = false

    var body: some View {
        Group {
            if gate.active, let deck, let started {
                TimelineView(.animation(minimumInterval: 1 / 24.0)) { _ in
                    let elapsed = max(0, ProcessInfo.processInfo.systemUptime - started)
                    let position = Int(elapsed * 24)
                    let index = cue.loops ? position % deck.images.count : min(position, deck.images.count - 1)
                    Image(decorative: deck.images[index], scale: 1)
                        .resizable().scaledToFit()
                }
            } else if gate.active, posterOnly {
                CinderReflection(amount: 0.7)
            }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
        .task(id: gate.active ? cue : nil) {
            deck = nil; started = nil; posterOnly = false
            guard gate.active else { return }
            let decoded = await CinderDeckCache.shared.read(cue)
            guard !Task.isCancelled else { return }
            if let decoded {
                deck = decoded
                started = ProcessInfo.processInfo.systemUptime
            } else {
                posterOnly = true
            }
            guard !cue.loops else { return }
            do { try await Task.sleep(for: .seconds(Double(cue.frames) / 24)) }
            catch { return }
            if !Task.isCancelled { deck = nil; started = nil; posterOnly = false }
        }
    }
}

struct CinderReflection: View {
    let amount: Double
    var turn: Double
    private var gate = CinderMotionGate()

    init(amount: Double, turn: Double = 0) {
        self.amount = amount
        self.turn = turn
    }

    private static let poster: UIImage? = {
        guard let url = Bundle.main.url(forResource: "cinder-poster", withExtension: "png") else { return nil }
        return UIImage(contentsOfFile: url.path)
    }()

    var body: some View {
        if gate.active, amount > 0, let art = Self.poster {
            let energy = min(1, amount)
            Image(uiImage: art)
                .resizable().scaledToFit()
                .opacity(0.24 + 0.59 * energy)
                .scaleEffect(0.83 + 0.24 * energy)
                .rotationEffect(.degrees(turn))
                .allowsHitTesting(false)
                .accessibilityHidden(true)
        }
    }
}
