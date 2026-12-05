import SwiftUI

@MainActor
struct ProfileVerificationFeed: ViewModifier {
    @ObservedObject var session: PulseSession
    let subject: String?
    let update: (WireVerificationBadge?) -> Void
    @Environment(\.scenePhase) private var phase

    func body(content: Content) -> some View {
        content
            .task(id: "\(session.sessionGeneration):\(subject ?? ""):\(phase)") {
                update(nil)
                guard let subject, !subject.isEmpty, phase == .active, session.ready else { return }
                let generation = session.sessionGeneration
                let client = session.api
                while !Task.isCancelled && session.sessionGeneration == generation {
                    let mark = try? await client.profileVerification(subject: subject)
                    guard !Task.isCancelled, session.sessionGeneration == generation,
                          session.api.baseURL == client.baseURL, session.viewer?.id == client.userId else { return }
                    update(mark)
                    do { try await Task.sleep(for: .seconds(30)) } catch { return }
                }
            }
            .onDisappear { update(nil) }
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
