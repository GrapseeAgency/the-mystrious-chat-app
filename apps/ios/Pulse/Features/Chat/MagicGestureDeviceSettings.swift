import SwiftUI

/// Reveal controls are device-local because sensor hardware and microphone
/// permission are granted on this device, not by another signed-in device.
enum MagicGestureDeviceSettings {
    static let swipe = "anuxeve.magic.swipe"
    static let shake = "anuxeve.magic.showShake"
    static let blow = "anuxeve.magic.showBlow"
    static let sensitivity="anuxeve.magic.sensitivity"
}


enum MagicGestureSensitivity:String,CaseIterable{
    case light,standard,firm
    var swipeDistance:CGFloat{switch self{case .light:30;case .standard:36;case .firm:52}}
    var shakeThreshold:Double{switch self{case .light:1.55;case .standard:1.70;case .firm:1.90}}
}

/// Both sensors share this main-actor lease; only the latest explicit arm can
/// listen. A permission sheet never acquires this lease.
@MainActor
enum MagicInputLease {
    private static var owner: UUID?
    private static var cancelOwner: (() -> Void)?

    static func take(_ id: UUID, cancel: @escaping () -> Void) {
        let previous = cancelOwner
        let previousOwner = owner
        owner = id
        cancelOwner = cancel
        if previousOwner != id { previous?() }
    }

    static func owns(_ id: UUID) -> Bool { owner == id }

    static func release(_ id: UUID) {
        guard owns(id) else { return }
        owner = nil
        cancelOwner = nil
    }
}

private struct MagicRevealSwipe: ViewModifier {
    let enabled: Bool
    let sensitivity: MagicGestureSensitivity
    let progress: (Double) -> Void
    let reveal: () -> Void
    @GestureState private var tracking = false

    private func fraction(_ travel: CGSize) -> Double {
        let horizontal = abs(travel.width)
        guard horizontal > 1.25 * abs(travel.height) else { return 0 }
        return min(1, Double(horizontal / sensitivity.swipeDistance))
    }
    func body(content: Content) -> some View {
        content
            .simultaneousGesture(DragGesture(minimumDistance:10)
                .updating($tracking) { _, state, _ in state = true }
                .onChanged { if enabled { progress(fraction($0.translation)) } }
                .onEnded { value in
                    let amount = fraction(value.translation)
                    if enabled, amount >= 1 { progress(amount); reveal() }
                    progress(0)
                }, including: enabled ? .all : .subviews)
            .onChange(of:tracking) { _, down in if !down { progress(0) } }
            .onChange(of:enabled) { _, _ in progress(0) }
            .onChange(of:sensitivity) { _, _ in progress(0) }
            .onDisappear { progress(0) }
            .id("\(enabled):\(sensitivity.rawValue)")
    }
}

extension View {
    func magicRevealSwipe(enabled: Bool, sensitivity: MagicGestureSensitivity,
                          progress: @escaping (Double) -> Void = { _ in }, reveal: @escaping () -> Void) -> some View {
        modifier(MagicRevealSwipe(enabled:enabled,sensitivity:sensitivity,progress:progress,reveal:reveal))
    }
}

/// A fixed physical study rather than a blur applied to real text: the
/// original body never enters the covered render or accessibility layout.
struct MagicFrostInk: View {
    let progress: Double
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    init(progress: Double) { self.progress = progress }

    var body: some View {
        if !raised && contrast != .increased {
            Image(decorative: "MagicFrostInk")
                .renderingMode(.original)
                .resizable().scaledToFit()
                .frame(maxWidth: 148, maxHeight: 25, alignment: .leading)
                .opacity(1 - 0.45 * min(1, max(0, progress)))
                .accessibilityHidden(true).allowsHitTesting(false)
        }
    }
}

struct MagicGestureSwipePractice: View {
    @AppStorage(MagicGestureDeviceSettings.swipe) private var swipe = true
    @AppStorage(MagicGestureDeviceSettings.sensitivity) private var sensitivityValue = "standard"
    @State private var revealed = false

    private var sensitivity: MagicGestureSensitivity {
        MagicGestureSensitivity(rawValue: sensitivityValue) ?? .standard
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Practice on this device. No motion sensor or microphone is used.")
                .font(.caption).foregroundStyle(.secondary)
            Button { revealed.toggle() } label: {
                Text(revealed ? "Revealed · Tap to reset" : (swipe ? "Practice reveal · Swipe or tap" : "Swipe is off · Tap to practice"))
                    .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                    .padding(.horizontal, 12)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.bordered)
            .magicRevealSwipe(enabled: swipe && !revealed, sensitivity: sensitivity) { revealed = true }
        }
        .onChange(of: swipe) { _, _ in revealed = false }
        .onChange(of: sensitivity) { _, _ in revealed = false }
    }
}
