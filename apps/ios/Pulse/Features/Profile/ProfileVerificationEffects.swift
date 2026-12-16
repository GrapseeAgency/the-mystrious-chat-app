import SwiftUI

@MainActor
struct ProfileVerificationFeed: ViewModifier {
    @ObservedObject var session: PulseSession
    let subject: String?
    let update: (WireVerificationBadge?) -> Void
    @Environment(\.scenePhase) private var phase
    @State private var visibleUntil: ContinuousClock.Instant?

    private struct FeedKey: Equatable {
        let scope: PulseProfileSignedScope?
        let phase: ScenePhase
        let ready: Bool
    }

    private var scope: PulseProfileSignedScope? {
        guard let subject, !subject.isEmpty else { return nil }
        return PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: subject)
    }

    func body(content: Content) -> some View {
        content
            .task(id: FeedKey(scope: scope, phase: phase, ready: session.ready)) {
                guard !Task.isCancelled else { return }
                clear()
                guard let activeScope = scope, phase == .active, session.ready else { return }
                let client = session.api, clock = ContinuousClock()
                while !Task.isCancelled && scope == activeScope && phase == .active {
                    let started = clock.now
                    let mark = try? await client.profileVerification(subject: activeScope.subject)
                    guard !Task.isCancelled, scope == activeScope, phase == .active, session.ready else { return }
                    let deadline = started.advanced(by: .seconds(30))
                    if let mark, deadline > clock.now {
                        visibleUntil = deadline
                        update(mark)
                    } else { clear() }
                    let next = max(started.advanced(by: .seconds(20)), clock.now.advanced(by: .seconds(1)))
                    do { try await clock.sleep(until: next, tolerance: .zero) } catch { return }
                }
            }
            .task(id: visibleUntil) {
                guard let deadline = visibleUntil else { return }
                do { try await ContinuousClock().sleep(until: deadline, tolerance: .zero) } catch { return }
                if !Task.isCancelled, visibleUntil == deadline { clear() }
            }
            .onChange(of: scope) { _, _ in clear() }
            .onDisappear { clear() }
    }

    private func clear() {
        visibleUntil = nil
        update(nil)
    }
}

struct ProfileVerificationRim: View {
    let badge: WireVerificationBadge?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @State private var start: ContinuousClock.Instant?
    @State private var presentedKind: String?

    private var motion: Bool { phase == .active && !reduceMotion && !PulseMotion.reduceMotion && intensity != .still }
    private var gentle: Bool { intensity == .gentle }
    private var duration: Duration { .milliseconds(gentle ? 650 : 890) }

    var body: some View {
        if phase == .active, let badge, ["community", "premium"].contains(badge.kind),
           let expires = PulseFormat.date(badge.validUntil), expires > Date() {
            TimelineView(.explicit([Date(), expires])) { frame in
                if frame.date < expires {
                    TimelineView(.animation(minimumInterval: 1.0 / 30, paused: !motion || start == nil)) { _ in
                        let fraction = motion ? start.map { min(1, max(0, $0.duration(to: ContinuousClock().now) / duration)) } ?? 0 : 0
                        mark(premium: badge.kind == "premium", progress: fraction)
                    }
                }
            }
            .task(id: "\(badge.kind):\(motion):\(gentle)") {
                start = nil
                guard motion, presentedKind != badge.kind, expires.timeIntervalSinceNow >= 1 else { return }
                presentedKind = badge.kind
                let began = ContinuousClock().now
                start = began
                do { try await Task.sleep(for: duration) } catch { return }
                if !Task.isCancelled && start == began { start = nil }
            }
            .accessibilityHidden(true)
            .allowsHitTesting(false)
            .onDisappear { start = nil }
        }
    }

    private func mark(premium: Bool, progress: Double) -> some View {
        Canvas { context, size in
            let center = CGPoint(x: size.width / 2, y: size.height / 2)
            let radius = min(size.width, size.height) / 2 - 1.1
            guard radius > 0 else { return }
            let tint = premium ? Color(red: 0.82, green: 0.68, blue: 1) : Color(red: 0.92, green: 0.78, blue: 0.45)
            let energy = (1 - abs(2 * progress - 1)) * (gentle ? 0.62 : 1)
            let current = -90.0 + 360 * progress
            func path(_ points: [CGPoint], close: Bool = true) -> Path {
                var p = Path()
                p.addLines(points)
                if close { p.closeSubpath() }
                return p
            }
            context.stroke(Path(ellipseIn: CGRect(x: center.x - radius, y: center.y - radius,
                width: 2 * radius, height: 2 * radius)), with: .color(tint.opacity(premium ? 0.56 : 0.71)), lineWidth: 1.05)
            if !premium {
                guard energy > 0 else { return }
                var glint = Path()
                glint.addArc(center: center, radius: radius, startAngle: .degrees(current),
                             endAngle: .degrees(current + 28), clockwise: false)
                context.stroke(glint, with: .color(tint.opacity(0.8 * energy)), style: StrokeStyle(lineWidth: 2, lineCap: .round))
                return
            }
            guard radius >= 9 else { return }
            let seat = radius - 1.6
            for index in 0..<12 {
                let angle = -90 + Double(index) * 30
                let outward = CGVector(dx: CGFloat(cos(angle * .pi / 180)), dy: CGFloat(sin(angle * .pi / 180)))
                let tangent = CGVector(dx: -outward.dy, dy: outward.dx)
                let middle = CGPoint(x: center.x + seat * outward.dx, y: center.y + seat * outward.dy)
                let tall: CGFloat = index.isMultiple(of: 3) ? 2 : 1.3
                let wide: CGFloat = index.isMultiple(of: 3) ? 2.55 : 1.75
                func shift(_ direction: CGVector, _ offset: CGFloat) -> CGPoint {
                    CGPoint(x: middle.x + direction.dx * offset, y: middle.y + direction.dy * offset)
                }
                let tip = shift(outward, tall), base = shift(outward, -tall)
                let left = shift(tangent, -wide), right = shift(tangent, wide)
                context.stroke(path([tip, right, base, left]), with: .color(tint.opacity(0.58)), lineWidth: 0.7)
                let distance = abs((current - angle + 540).truncatingRemainder(dividingBy: 360) - 180)
                let reflection = max(0, 1 - distance / 44) * energy
                if reflection > 0 {
                    context.fill(path([tip, left, right]), with: .color(Color.white.opacity(0.92 * reflection)))
                    context.stroke(path([left, right], close: false), with: .color(tint.opacity(0.78 * reflection)), lineWidth: 0.7)
                }
            }
        }
    }
}

/// The profile-only glint doesn't change the verification mark or its VoiceOver label.
struct ProfileVerifiedNameMark: View {
    let badge: WireVerificationBadge?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.pulseAnimationIntensity) private var intensity
    @State private var playedExpiry: Date?

    var body: some View {
        PulseVerifiedMark(badge: badge)
            .overlay(alignment: .topTrailing) {
                if let badge, badge.kind == "standard", phase == .active,
                   !reduceMotion, !PulseMotion.reduceMotion, intensity != .still, let expiry = PulseFormat.date(badge.validUntil), expiry > Date() {
                    Glint(expiry: expiry, playedExpiry: $playedExpiry)
                        .frame(width: 5, height: 5)
                        .offset(x: 2, y: -2)
                        .allowsHitTesting(false)
                        .accessibilityHidden(true)
                        .id(expiry)
                }
            }
    }

    private struct Glint: View {
        let expiry: Date
        @Binding var playedExpiry: Date?
        @State private var light = 0.0

        var body: some View {
            TimelineView(.explicit([Date(), expiry])) { frame in
                if frame.date < expiry {
                    Path { path in
                        path.move(to: CGPoint(x: 2.5, y: 0))
                        for point in [CGPoint(x: 3.1, y: 1.9), CGPoint(x: 5, y: 2.5),
                                      CGPoint(x: 3.1, y: 3.1), CGPoint(x: 2.5, y: 5),
                                      CGPoint(x: 1.9, y: 3.1), CGPoint(x: 0, y: 2.5),
                                      CGPoint(x: 1.9, y: 1.9)] { path.addLine(to: point) }
                        path.closeSubpath()
                    }
                    .fill(Color(red: 0.73, green: 0.87, blue: 1))
                    .opacity(light * 0.8)
                }
            }
            .task(id: expiry) {
                guard !Task.isCancelled, playedExpiry != expiry, expiry.timeIntervalSinceNow >= 0.75 else { return }
                playedExpiry = expiry
                withAnimation(.easeOut(duration: 0.16)) { light = 1 }
                do { try await Task.sleep(for: .milliseconds(160)) } catch { return }
                guard !Task.isCancelled else { return }
                withAnimation(.easeIn(duration: 0.48)) { light = 0 }
            }
        }
    }
}
