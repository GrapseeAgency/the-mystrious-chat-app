import ImageIO
import SwiftUI

/// The only retained data are the original authored decoration cells.
private struct PressroomDeck: @unchecked Sendable {
    let cells: [CGImage]
}

private actor PressroomDeckCache {
    static let shared = PressroomDeckCache()
    private var tried = false
    private var cached: PressroomDeck?
    func read() -> PressroomDeck? {
        if tried { return cached }
        tried = true
        guard let url = Bundle.main.url(forResource: "anuxeve-pressroom-atlas", withExtension: "png"),
              let provider = CGImageSourceCreateWithURL(url as CFURL, nil),
              let sheet = CGImageSourceCreateImageAtIndex(provider, 0, [kCGImageSourceShouldCacheImmediately: true] as CFDictionary),
              sheet.width == 1024, sheet.height == 512 else { return nil }
        let images = (0..<32).compactMap { index in
            sheet.cropping(to: CGRect(x: index % 8 * 128, y: index / 8 * 128, width: 128, height: 128))
        }
        guard images.count == 32 else { return nil }
        let deck = PressroomDeck(cells: images)
        cached = deck
        return deck
    }
}

enum PressroomCells {
    static func iris(_ pressure: Double) -> Double { min(1, max(0, pressure)) * 18 }
    static let typeRest = 19.0
    static let typeLeft = 20.0
    static let typeRight = 21.0
    static let petal = 22.0
    static let current = 23.0
    static let facet = 24.0
    static func masque(_ avatar: String) -> Double? {
        switch avatar {
        case "hare": 25
        case "heron": 26
        case "moth": 27
        case "fox": 28
        default: nil
        }
    }
    static func inkSeal(_ fraction: Double) -> Double { 29 + min(1, max(0, fraction)) * 2 }
}

/// An input sampler, not a film player. It cannot send or reveal anything.
struct PressroomMaterial<Fallback: View>: View {
    let cell: Double
    var light: Double = 1
    var enabled: Bool = true
    private let fallback: () -> Fallback
    @State private var deck: PressroomDeck?

    init(cell: Double, light: Double = 1, enabled: Bool = true, @ViewBuilder fallback: @escaping () -> Fallback) {
        self.cell = cell
        self.light = light
        self.enabled = enabled
        self.fallback = fallback
    }

    var body: some View {
        Group {
            if enabled, cell.isFinite, let deck {
                let position = min(Double(deck.cells.count - 1), max(0, cell))
                let left = Int(position), right = min(left + 1, deck.cells.count - 1)
                let fraction = position - Double(left)
                ZStack {
                    frame(deck.cells[left]).opacity(light)
                    if right != left && fraction > 0 { frame(deck.cells[right]).opacity(fraction * light) }
                }
            } else {
                fallback()
            }
        }
        .task(id: enabled) {
            guard enabled else { deck = nil; return }
            let art = await PressroomDeckCache.shared.read()
            if !Task.isCancelled { deck = art }
        }
        .allowsHitTesting(false)
        .accessibilityHidden(true)
    }

    private func frame(_ image: CGImage) -> some View {
        Image(decorative: image, scale: 1).resizable().interpolation(.medium).scaledToFit()
    }
}
