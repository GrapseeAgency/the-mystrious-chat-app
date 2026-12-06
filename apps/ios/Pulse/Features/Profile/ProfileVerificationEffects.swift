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
    @State private var sweep: Double = 0

    private var motion: Bool { phase == .active && !reduceMotion && !PulseMotion.reduceMotion }

    var body: some View {
        if let badge, ["community", "premium"].contains(badge.kind),
           let expires = PulseFormat.date(badge.validUntil), expires > Date() {
            let tint = badge.kind == "community"
                ? Color(red: 0.92, green: 0.78, blue: 0.45) : Color(red: 0.82, green: 0.68, blue: 1)
            TimelineView(.explicit([Date(), expires])) { frame in
                if frame.date < expires {
                    Circle().inset(by: 1).stroke(tint.opacity(0.71), lineWidth: 1.1)
                        .overlay {
                            if motion {
                                Circle().trim(from: 0, to: 0.075)
                                    .stroke(badge.kind == "premium" ? Color(red: 0.97, green: 0.92, blue: 1) : tint,
                                        style: StrokeStyle(lineWidth: 2.1, lineCap: .round))
                                    .rotationEffect(.degrees(-90 + 360 * sweep))
                                    .opacity(1 - abs(sweep * 2 - 1))
                            }
                        }
                }
            }
            .task(id: "\(badge.kind):\(motion)") {
                sweep = 0
                if motion { withAnimation(.linear(duration: 0.87)) { sweep = 1 } }
            }
            .accessibilityHidden(true)
            .allowsHitTesting(false)
        }
    }
}

/// The profile-only glint doesn't change the verification mark or its VoiceOver label.
struct ProfileVerifiedNameMark: View {
    let badge: WireVerificationBadge?
    @Environment(\.scenePhase) private var phase
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var playedExpiry: Date?

    var body: some View {
        PulseVerifiedMark(badge: badge)
            .overlay(alignment: .topTrailing) {
                if let badge, badge.kind == "standard", phase == .active,
                   !reduceMotion, !PulseMotion.reduceMotion, let expiry = PulseFormat.date(badge.validUntil), expiry > Date() {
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
