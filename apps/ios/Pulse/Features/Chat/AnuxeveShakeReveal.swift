import CoreMotion
import SwiftUI

/// Single foreground sensor lease. Nothing is stored or sent to the server.
@MainActor
private enum MagicShakeLease {
    static let motion = CMMotionManager()
    private static var owner: UUID?
    private static var displaced: (() -> Void)?

    static func start(_ id: UUID, displaced handler: @escaping () -> Void) -> Bool {
        guard motion.isAccelerometerAvailable else { return false }
        let previous = displaced
        owner = id
        displaced = handler
        previous?()
        motion.stopAccelerometerUpdates()
        motion.accelerometerUpdateInterval = 1.0 / 40
        motion.startAccelerometerUpdates()
        return true
    }

    static func owns(_ id: UUID) -> Bool { owner == id }

    static func stop(_ id: UUID) {
        guard owns(id) else { return }
        motion.stopAccelerometerUpdates()
        owner = nil
        displaced = nil
    }
}

@MainActor
struct AnuxeveShakeReveal: View {
    let reveal: () -> Void
    @Environment(\.scenePhase) private var scenePhase
    @State private var lease: UUID?

    var body: some View {
        if MagicShakeLease.motion.isAccelerometerAvailable {
            Button {
                if let lease {
                    MagicShakeLease.stop(lease)
                    self.lease = nil
                } else if scenePhase == .active {
                    lease = UUID()
                }
            } label: {
                Text(lease == nil ? "Enable shake reveal" : "Shake now · Cancel")
                    .font(.caption)
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityHint(lease == nil ? "Listens for one shake for up to eight seconds." : "Stops listening for a shake.")
            .task(id: lease) {
                guard let id = lease, scenePhase == .active,
                      MagicShakeLease.start(id, displaced: { if lease == id { lease = nil } }) else { return }
                defer { MagicShakeLease.stop(id) }
                let started = ProcessInfo.processInfo.systemUptime
                var lastSample = -Double.infinity
                var first: (CMAcceleration, TimeInterval)?
                while !Task.isCancelled, MagicShakeLease.owns(id), scenePhase == .active, lease == id {
                    let now = ProcessInfo.processInfo.systemUptime
                    if now - started >= 8 { break }
                    if now - started >= 0.15, let sample = MagicShakeLease.motion.accelerometerData,
                       sample.timestamp > lastSample {
                        lastSample = sample.timestamp
                        let vector = sample.acceleration
                        let magnitude = vector.x * vector.x + vector.y * vector.y + vector.z * vector.z
                        if magnitude >= 1.7 * 1.7 {
                            if let (prior, time) = first, sample.timestamp - time <= 0.70 {
                                let dot = prior.x * vector.x + prior.y * vector.y + prior.z * vector.z
                                if sample.timestamp - time >= 0.075, dot <= -0.5 {
                                    lease = nil
                                    MagicShakeLease.stop(id)
                                    reveal()
                                    return
                                }
                            } else {
                                first = (vector, sample.timestamp)
                            }
                        }
                    }
                    do { try await Task.sleep(nanoseconds: 25_000_000) } catch { return }
                }
                if lease == id { lease = nil }
            }
            .onChange(of: scenePhase) { _, phase in
                if phase != .active { disarm() }
            }
            .onDisappear { disarm() }
        }
    }

    private func disarm() {
        if let lease { MagicShakeLease.stop(lease) }
        lease = nil
    }
}
