import SwiftUI

@MainActor
struct NativePriorityContactControl: View {
    @ObservedObject var session: PulseSession
    let peer: String
    @Environment(\.scenePhase) private var scenePhase
    @State private var receipt: NativePriorityContactReceipt?
    @State private var request: Task<Void, Never>?
    @State private var message: String?
    @State private var generation = UUID()

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if let state = receipt, state.eligible, state.userId == session.viewer?.id, state.peerId == peer {
                Toggle("Priority contact", isOn: Binding(get: { state.enabled }, set: { apply($0, state: state) }))
                    .disabled(request != nil)
                Text("Direct alerts can come through Quiet Hours. Chat mute and Do Not Disturb still apply.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                if let message {
                    Text(message).font(.caption).foregroundStyle(.secondary)
                }
            }
        }
        .task(id: "\(session.sessionGeneration):\(peer):\(scenePhase)") {
            guard scenePhase == .active else { return }
            let api = session.api, epoch = session.sessionGeneration
            while !Task.isCancelled && owns(api, epoch) {
                if request == nil {
                    let ticket = generation
                    let next = try? await api.nativePriorityContact(peer: peer)
                    if owns(api, epoch) && ticket == generation && request == nil { receipt = next }
                }
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .onDisappear { reset() }
        .onChange(of: session.sessionGeneration) { _, _ in reset() }
        .onChange(of: peer) { _, _ in reset() }
    }

    private func owns(_ api: PulseAPIClient, _ epoch: UUID) -> Bool {
        !Task.isCancelled && session.sessionGeneration == epoch && api.userId == session.viewer?.id && session.api.baseURL == api.baseURL
    }

    private func apply(_ enabled: Bool, state: NativePriorityContactReceipt) {
        guard request == nil, state.eligible, enabled != state.enabled else { return }
        let api = session.api, epoch = session.sessionGeneration
        let ticket = UUID()
        generation = ticket
        message = nil
        request = Task {
            defer { if generation == ticket { request = nil } }
            do {
                let accepted = try await api.setNativePriorityContact(peer: peer, enabled: enabled, revision: state.revision)
                if owns(api, epoch) && generation == ticket { receipt = accepted }
            } catch {
                guard owns(api, epoch), generation == ticket else { return }
                message = "The priority setting wasn’t confirmed."
                let fresh = try? await api.nativePriorityContact(peer: peer)
                if owns(api, epoch) && generation == ticket { receipt = fresh }
            }
        }
    }

    private func reset() {
        generation = UUID()
        request?.cancel()
        request = nil
        receipt = nil
        message = nil
    }
}
