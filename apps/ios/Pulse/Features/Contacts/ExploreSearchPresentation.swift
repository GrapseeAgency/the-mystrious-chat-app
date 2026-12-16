import SwiftUI

func exploreSearchIssue(_ needle: String) -> String? {
    if needle.hasPrefix("@") {
        let handle = needle.dropFirst()
        if handle.count < 3 { return "Enter the full username after @ (3–32 characters)." }
        if handle.count > 32 { return "A username can have up to 32 characters after @." }
        let valid = handle.utf8.allSatisfy { byte in
            (97...122).contains(byte) || (65...90).contains(byte) || (48...57).contains(byte) || byte == 95
        }
        return valid ? nil : "Use letters, numbers or underscores after @."
    }
    if needle.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) { return "Use a single line for a name." }
    return needle.utf8.count > 128 ? "That name is too long. Try a shorter part." : nil
}

private struct ExploreIndexGlyph: Shape {
    var registered: CGFloat
    var animatableData: CGFloat {
        get { registered }
        set { registered = newValue }
    }
    func path(in rect: CGRect) -> Path {
        let u = min(rect.width, rect.height) / 20
        let slide = registered * 2
        func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint {
            CGPoint(x: rect.minX + x*u, y: rect.minY + y*u)
        }
        var p = Path()
        p.move(to: pt(3+slide, 9)); p.addLine(to: pt(3+slide, 5)); p.addLine(to: pt(8+slide, 5))
        p.move(to: pt(17-slide, 11)); p.addLine(to: pt(17-slide, 15)); p.addLine(to: pt(12-slide, 15))
        p.move(to: pt(8+registered, 10)); p.addLine(to: pt(12-registered, 10))
        return p
    }
}

/// An accessory of the row's existing button, not a navigation control or lookup result.
struct ExploreProfileIndexMark: View {
    let checking: Bool
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    var body: some View {
        ExploreIndexGlyph(registered: checking ? 1 : 0)
            .stroke(style: StrokeStyle(lineWidth: 1.4, lineCap: .round, lineJoin: .round))
            .frame(width: 20, height: 20)
            .foregroundStyle(.secondary)
            .animation(reduceMotion || PulseMotion.reduceMotion || intensity == .still ? nil :
                .easeInOut(duration: intensity == .gentle ? 0.22 : 0.155), value: checking)
            .accessibilityHidden(true).allowsHitTesting(false)
    }
}
