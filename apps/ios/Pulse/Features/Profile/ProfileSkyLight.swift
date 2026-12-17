import SwiftUI

/// Monotonic presentation time. Local wall time chooses the palette separately.
struct ProfileSkyMotion {
    private var accumulated: Double = 0
    private var runningSince: ContinuousClock.Instant?
    private var openingSince: ContinuousClock.Instant?
    private var openingUsed = false
    private var rate: Double = 1

    private func seconds(_ start: ContinuousClock.Instant, _ end: ContinuousClock.Instant) -> Double {
        let d = start.duration(to: end).components
        return max(0, Double(d.seconds) + Double(d.attoseconds) / 1e18)
    }

    mutating func update(active: Bool, skipOpening: Bool, gentle: Bool, at now: ContinuousClock.Instant) {
        if skipOpening {
            openingUsed = true
            openingSince = nil
        }
        let nextRate = gentle ? 0.52 : 1.0
        if let start = runningSince {
            if active && nextRate == rate { return }
            accumulated += seconds(start, now) * rate
            runningSince = nil
        }
        rate = nextRate
        if active {
            runningSince = now
            if !openingUsed {
                openingUsed = true
                openingSince = now
            }
        } else {
            // Scrolling back or returning from suspension must not replay an opening.
            openingSince = nil
        }
    }

    /// Freeze the cirrus at its last visible phase instead of centering it.
    func carriedPhase(at now: ContinuousClock.Instant) -> Double {
        accumulated + (runningSince.map { seconds($0, now) * rate } ?? 0)
    }

    func sample(moving: Bool, at now: ContinuousClock.Instant) -> (phase: Double, opening: CGFloat) {
        guard moving, let start = runningSince else { return (0, 0) }
        let phase = accumulated + seconds(start, now) * rate
        guard let onset = openingSince else { return (phase, 0) }
        let t = min(1, seconds(onset, now) / 1.15)
        let lift = 16 * t * t * (1-t) * (1-t)
        return (phase, CGFloat(lift * (rate < 1 ? 0.45 : 1.0)))
    }
}

enum ProfileSkyLight {
    static func halo(_ context: GraphicsContext, center: CGPoint, unit: CGFloat, color: Color,
                     night: Bool, opening: CGFloat) {
        guard unit > 0 else { return }
        let r = (night ? 42.0 : 68.0) * unit * (1 - 0.055 * opening)
        let gradient = Gradient(stops: [
            .init(color: color.opacity(night ? 0.18 : 0.42), location: 0),
            .init(color: color.opacity(night ? 0.10 : 0.28), location: 0.27),
            .init(color: color.opacity(night ? 0.032 : 0.095), location: 0.62),
            .init(color: color.opacity(0), location: 1)
        ])
        let bounds = CGRect(x: center.x-r, y: center.y-r, width: 2*r, height: 2*r)
        context.fill(Path(ellipseIn: bounds), with: .radialGradient(gradient, center: center,
                                                                     startRadius: 0, endRadius: r))
    }

    static func cirrus(_ context: GraphicsContext, size: CGSize, tone: Color, night: Bool,
                       phase: Double, opening: CGFloat) {
        let w = size.width, h = size.height
        guard w > 1, h > 1 else { return }
        let width = max(w * 1.055, h * 2.90), height = width * 0.25
        let x = (w-width)*0.5 + w * (0.006 * CGFloat(sin(phase * 0.095)) - 0.016 * opening)
        let y = h * (0.37 - 0.012 * opening) - height * 0.46
        var ink = context
        ink.opacity = (night ? 0.34 : 0.60) * (1 - 0.24 * Double(opening))
        var image = ink.resolve(Image("ProfileCirrus").renderingMode(.template))
        image.shading = .color(tone)
        ink.draw(image, in: CGRect(x: x, y: y, width: width, height: height))
    }
}
