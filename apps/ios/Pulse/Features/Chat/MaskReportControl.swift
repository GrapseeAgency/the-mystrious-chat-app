import SwiftUI

/// No account lookup: the moderation endpoint resolves only this reviewed message/mask pair.
struct MaskReportControl: View {
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    @Environment(\.scenePhase) private var phase
    @State private var reviewing = false
    @State private var sending = false
    @State private var accepted = false
    @State private var failed = false
    @State private var review: UUID?

    var body: some View {
        Button {
            review = session.sessionGeneration
            reviewing = true
        } label: {
            Text(accepted ? "Reported" : sending ? "Reporting…" : failed ? "Not confirmed · Retry" : "Report masked message")
                .font(.caption)
                .frame(minHeight: 44)
        }
        .buttonStyle(.plain)
        .disabled(sending || accepted)
        .confirmationDialog("Report this masked message?", isPresented: $reviewing, titleVisibility: .visible) {
            ForEach(["harassment", "spam", "unsafe", "other"], id: \.self) { reason in
                Button(reason.capitalized) { submit(reason) }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Choosing a reason shares this message privately with moderation. It won’t reveal the sender to you.")
        }
        .onChange(of: phase) { _, state in if state != .active { reviewing = false; review = nil } }
        .onChange(of: session.sessionGeneration) { _, _ in reviewing = false; review = nil; accepted = false; failed = false }
    }

    @MainActor private func submit(_ reason: String) {
        guard let epoch = review, epoch == session.sessionGeneration, phase == .active, !sending,
              session.ready, session.isForeground, session.activeRoomId == message.conversationId,
              session.api.userId == session.viewer?.id, message.mask != nil,
              PulseRemediationLogic.isAlive(message.expiresAt) else { return }
        let api = session.api
        sending = true
        Task {
            defer { sending = false }
            guard session.sessionGeneration == epoch, session.activeRoomId == message.conversationId else { return }
            do {
                try await api.reportMaskedMessage(message, reason: reason)
                if session.sessionGeneration == epoch { accepted = true }
            } catch {
                if session.sessionGeneration == epoch { failed = true }
            }
        }
    }
}
