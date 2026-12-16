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
    var sensitivity:MagicGestureSensitivity = .standard
    let reveal: () -> Void
    var idleLabel = "Enable shake reveal"
    var reportProgress: ((Double?) -> Void)? = nil
    var readerAllowsInput: (@MainActor () -> Bool)? = nil
    @Environment(\.scenePhase) private var scenePhase
    @State private var lease: UUID?
    @State private var feedback: String?

    var body: some View {
        if MagicShakeLease.motion.isAccelerometerAvailable {
            Button {
                feedback = nil
                if lease != nil {
                    disarm()
                } else if scenePhase == .active, readerAllowsInput?() != false {
                    let id = UUID()
                    MagicInputLease.take(id) { if lease == id { disarm() } }
                    lease = id
                }
            } label: {
                Text(lease == nil ? idleLabel : "Shake now · Cancel")
                    .font(.caption)
                    .frame(minHeight: 44)
                    .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityHint(lease == nil ? "Listens for one shake for up to eight seconds." : "Stops listening for a shake.")
            .task(id: lease) {
                guard let id = lease, scenePhase == .active, MagicInputLease.owns(id) else { return }
                guard readerAllowsInput?() != false else { disarm(); return }
                defer {
                    if MagicInputLease.owns(id) { reportProgress?(nil) }
                    MagicShakeLease.stop(id)
                    MagicInputLease.release(id)
                }
                guard MagicShakeLease.start(id, displaced: { if lease == id { disarm() } }) else {
                    disarm()
                    return
                }
                reportProgress?(0)
                let started = ProcessInfo.processInfo.systemUptime
                var lastSample = -Double.infinity
                var first: (CMAcceleration, TimeInterval)?
                while !Task.isCancelled, MagicInputLease.owns(id), MagicShakeLease.owns(id), scenePhase == .active,
                      lease == id, readerAllowsInput?() != false {
                    let now = ProcessInfo.processInfo.systemUptime
                    if now - started >= 8 { break }
                    if now - started >= 0.15, let sample = MagicShakeLease.motion.accelerometerData,
                       sample.timestamp > lastSample {
                        lastSample = sample.timestamp
                        let vector = sample.acceleration
                        let magnitude = vector.x * vector.x + vector.y * vector.y + vector.z * vector.z
                        let limit=sensitivity.shakeThreshold
                        if let (_, time) = first, sample.timestamp - time > 0.70 {
                            first = nil
                            reportProgress?(0)
                        }
                        if magnitude >= limit * limit {
                            if let (prior, time) = first, sample.timestamp - time <= 0.70 {
                                let dot = prior.x * vector.x + prior.y * vector.y + prior.z * vector.z
                                if sample.timestamp - time >= 0.075, dot <= -0.5 {
                                    lease = nil
                                    MagicShakeLease.stop(id)
                                    reportProgress?(1)
                                    reveal()
                                    return
                                }
                            } else {
                                first = (vector, sample.timestamp)
                                reportProgress?(0.5)
                            }
                        }
                    }
                    do { try await Task.sleep(nanoseconds: 25_000_000) } catch { return }
                }
                if lease == id {
                    lease = nil
                    if reportProgress != nil, readerAllowsInput?() != false {
                        feedback = "No full shake detected. Try again or tap the cover."
                    }
                }
            }
            .onChange(of:sensitivity){_,_ in disarm()}
            .onChange(of: scenePhase) { _, phase in
                if phase != .active { disarm() }
            }
            .onDisappear { disarm() }
            if let feedback { Text(feedback).font(.caption2) }
        }
    }

    private func disarm() {
        if let lease {
            MagicShakeLease.stop(lease)
            MagicInputLease.release(lease)
        }
        lease = nil
        reportProgress?(nil)
    }
}
