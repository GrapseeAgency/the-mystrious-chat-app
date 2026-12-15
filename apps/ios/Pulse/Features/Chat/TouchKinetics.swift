import SwiftUI

/// The last touch and its smoothed velocity are local to the mounted gesture.
struct TouchKinetics {
    private(set) var point: CGPoint
    private(set) var at: TimeInterval
    private var velocity: CGSize = .zero

    init(point: CGPoint, at: TimeInterval) {
        self.point = point
        self.at = at
    }

    mutating func move(_ next: CGPoint, at now: TimeInterval, limit: CGFloat) -> CGSize {
        let elapsed = now - at
        guard elapsed > 0 else { return velocity }
        let span = CGFloat(elapsed)
        let delta: CGSize = elapsed > 0.105 ? .zero : CGSize(width: (next.x - point.x) / span, height: (next.y - point.y) / span)
        let length = hypot(delta.width, delta.height)
        let scale = length > limit ? limit / length : 1
        let weight = CGFloat(1 - exp(-elapsed / 0.024))
        velocity = CGSize(width: velocity.width * (1 - weight) + delta.width * scale * weight,
                          height: velocity.height * (1 - weight) + delta.height * scale * weight)
        point = next; at = now
        return velocity
    }

    func released(at now: TimeInterval) -> CGSize {
        let age = max(0, now - at)
        guard age <= 0.086 else { return .zero }
        let damping = CGFloat(exp(-age / 0.057))
        return CGSize(width: velocity.width * damping, height: velocity.height * damping)
    }
}

struct ContactReturn {
    let from: CGSize
    let velocity: CGSize
    let started: TimeInterval
    let rate: CGFloat
    let id = UUID()

    func displacement(at now: TimeInterval) -> CGSize {
        let time = CGFloat(max(0, now - started))
        let damp = exp(-rate * time)
        return CGSize(width: (from.width + (velocity.width + from.width * rate) * time) * damp,
                      height: (from.height + (velocity.height + from.height * rate) * time) * damp)
    }
}
