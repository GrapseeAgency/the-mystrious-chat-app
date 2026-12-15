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

struct MagicVeilContact {
    let position: CGPoint
    let pace: CGFloat
    let direction: CGFloat
}

private struct MagicTouchBounds: PreferenceKey {
    static var defaultValue: CGSize { .zero }
    static func reduce(value: inout CGSize, nextValue: () -> CGSize) { value = nextValue() }
}

private struct MagicThreadGestureKey: EnvironmentKey {
    static let defaultValue = false
}

extension EnvironmentValues {
    var pulsePreciseMagicThread: Bool {
        get { self[MagicThreadGestureKey.self] }
        set { self[MagicThreadGestureKey.self] = newValue }
    }
}

private enum MagicThreadSwipeAxis: Equatable { case horizontal, yielded }

private struct MagicRevealSwipe: ViewModifier {
    let enabled: Bool
    let sensitivity: MagicGestureSensitivity
    let progress: (Double) -> Void
    let contact: ((MagicVeilContact?) -> Void)?
    let threadDrag: ((Bool) -> Void)?
    let reveal: () -> Void
    @GestureState private var tracking = false
    @State private var bounds: CGSize = .zero
    @State private var kinetics: TouchKinetics?
    @State private var threadAxis: MagicThreadSwipeAxis?
    @State private var threadVisit: UUID?

    private func fraction(_ travel: CGSize) -> Double {
        let horizontal = abs(travel.width)
        guard horizontal > 1.25 * abs(travel.height) else { return 0 }
        return min(1, Double(horizontal / sensitivity.swipeDistance))
    }

    private func follow(_ value: DragGesture.Value) {
        let amount = fraction(value.translation)
        progress(amount)
        if amount <= 0, threadDrag != nil { contact?(nil) }
        guard let contact, amount > 0, bounds.width > 0, bounds.height > 0 else { return }
        let now = ProcessInfo.processInfo.systemUptime
        var sample = kinetics ?? TouchKinetics(point: value.startLocation, at: now - 0.016)
        let speed = sample.move(value.location, at: now, limit: bounds.width * 14)
        kinetics = sample
        let x = min(1, max(0, value.location.x / bounds.width))
        let y = min(1, max(0, value.location.y / bounds.height))
        contact(MagicVeilContact(position: CGPoint(x:x,y:y),
            pace: min(1, hypot(speed.width, speed.height) / (bounds.width * 8)),
            direction: value.translation.width < 0 ? -1 : 1))
    }

    private func reset() {
        progress(0); contact?(nil); kinetics = nil
        threadAxis = nil; threadVisit = nil; threadDrag?(false)
    }

    private func changed(_ value: DragGesture.Value) {
        if let threadDrag {
            if threadAxis == nil {
                // This press belongs to the first direction, even if a scrolling
                // finger drifts sideways later. Never turn it into a new swipe.
                threadVisit = UUID()
                threadAxis = enabled && fraction(value.translation) > 0 ? .horizontal : .yielded
                threadDrag(true)
            }
            guard threadAxis == .horizontal else { return }
        }
        if enabled { follow(value) }
    }

    func body(content: Content) -> some View {
        content
            .background {
                if contact != nil {
                    GeometryReader { cover in
                        Color.clear.preference(key: MagicTouchBounds.self, value: cover.size)
                    }.allowsHitTesting(false)
                }
            }
            .onPreferenceChange(MagicTouchBounds.self) { bounds = $0 }
            .simultaneousGesture(DragGesture(minimumDistance: 10)
                .updating($tracking) { _, state, _ in state = true }
                .onChanged { changed($0) }
                .onEnded { value in
                    if enabled && (threadDrag == nil || threadAxis == .horizontal) && fraction(value.translation) >= 1 {
                        follow(value); reveal()
                    }
                    reset()
                }, including: enabled || threadDrag != nil ? .all : .subviews)
            .onChange(of: tracking) { _, down in
                guard !down else { return }
                guard let visit = threadVisit else { reset(); return }
                // Give the actual release handler the first claim in this
                // transaction; a cancelled drag must only withdraw its preview.
                Task { @MainActor in
                    await Task.yield()
                    if threadVisit == visit && !tracking { reset() }
                }
            }
            .onChange(of: enabled) { _, _ in reset() }
            .onChange(of: sensitivity) { _, _ in reset() }
            .onDisappear { reset() }
            .id("\(enabled):\(sensitivity.rawValue):\(threadDrag != nil)")
    }
}

extension View {
    func magicRevealSwipe(enabled: Bool, sensitivity: MagicGestureSensitivity,
                          progress: @escaping (Double) -> Void = { _ in },
                          contact: ((MagicVeilContact?) -> Void)? = nil, threadDrag: ((Bool) -> Void)? = nil,
                          reveal: @escaping () -> Void) -> some View {
        modifier(MagicRevealSwipe(enabled:enabled,sensitivity:sensitivity,progress:progress,contact:contact,
                                  threadDrag:threadDrag,reveal:reveal))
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
