import SwiftUI

/// Wave 3 - call history (the CALL-LOG half of the wave). Renders the
/// single-writer REST rows cached in callLogCache, refreshed from
/// GET /api/calls on entry. All eight directive cases:
///   outgoing accepted   → arrow.up + "Outgoing · duration"
///   outgoing declined   → arrow.up + "Declined"
///   outgoing cancelled  → arrow.up + "No answer" (wire collapses cancel/timeout → missed)
///   incoming accepted   → arrow.down + "Incoming · duration"
///   incoming declined   → arrow.down + "Declined"
///   incoming missed     → arrow.down.right + "Missed" (caller cancel / 30s timeout)
///   timeout             → caller side of the same row ("No answer")
///   completed           → any connected call that ended normally (duration > 0)
/// R2-D - rows follow the web calls-page contract: "tap a row to reopen the
/// chat" (onOpenConversation) plus a redial affordance whenever the row
/// carries a peer (the row knows its conversation + peer denormalized).
struct CallsHistoryView: View {
    @ObservedObject var session: PulseSession
    @Environment(\.dismiss) private var dismiss
    /// R2-D - web calls-page.tsx `onOpenConversation(item.conversationId)`
    /// parity: the consumer closes the sheet and routes into the chat.
    var onOpenConversation: ((String) -> Void)? = nil

    @State private var loading = true
    @State private var refreshTicket = UUID()
    @State private var ownerEpoch: UUID?
    @State private var rows: [CallLogEntry] = []
    @State private var loadError: String?
    @State private var redialBusyId: String?

    var body: some View {
        NavigationStack {
            Group {
                if ownerEpoch != session.sessionGeneration || (loading && rows.isEmpty) {
                    ProgressView("Loading calls…").tint(PulseTheme.emberGlowTop)
                } else if rows.isEmpty, let loadError {
                    VStack(spacing: 12) {
                        Label("Could not load calls", systemImage: "phone.badge.clock").font(.headline)
                        Text(loadError).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                            .multilineTextAlignment(.center)
                        Button("Retry") { Task { await refresh() } }
                    }
                    .padding(20)
                    .modifier(PulseBotanicalPanelChrome())
                } else if rows.isEmpty {
                    ContentUnavailableCompat(
                        title: "No calls yet",
                        systemImage: "phone.badge.clock",
                        note: "Calls you make and take will show up here.",
                    )
                } else {
                    List {
                        if let loadError {
                            Text(loadError).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                        }
                        ForEach(rows) { row in
                            CallHistoryRow(
                                row: row,
                                redialBusy: redialBusyId == row.id,
                                onOpen: {
                                    guard ownerEpoch == session.sessionGeneration else { return }
                                    PulseHaptics.tap()
                                    onOpenConversation?(row.conversationId)
                                },
                                onRedial: { redial(row) },
                            )
                            .listRowBackground(PulseTheme.emberChrome.opacity(0.78))
                            .listRowSeparatorTint(PulseTheme.hairlinePanel)
                        }
                    }
                    .listStyle(.insetGrouped)
                }
            }
            .scrollContentBackground(.hidden)
            .seasonalSubpage()
            .tint(PulseTheme.emberGlowTop)
            .navigationTitle("Calls")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Done") { dismiss() }
                }
            }
            .refreshable { await refresh() }
            .task(id: session.sessionGeneration) { await refresh() }
        }
    }

    /// Cache first (instant paint), then the server (truth) - the store
    /// prunes rows the endpoint no longer lists.
    @MainActor private func refresh() async {
        let epoch = session.sessionGeneration, ticket = UUID()
        if ownerEpoch != epoch {
            rows = []; loadError = nil; redialBusyId = nil
            ownerEpoch = epoch
        }
        refreshTicket = ticket
        loading = true
        defer { if refreshTicket == ticket { loading = false } }
        if let store = session.store, let cached = try? store.callLog() {
            rows = cached
        }
        guard let viewer = session.viewer, let store = session.store else {
            loadError = "Call history is not available for this session."
            return
        }
        do {
            let items = try await session.api.callHistory(userId: viewer.id)
            guard !Task.isCancelled, session.sessionGeneration == epoch, refreshTicket == ticket, session.store === store else { return }
            try store.syncCallLog(from: items)
            rows = try store.callLog()
            loadError = nil
        } catch {
            guard !Task.isCancelled, session.sessionGeneration == epoch, refreshTicket == ticket else { return }
            loadError = ChatsViewModel.describe(error)
        }
    }

    /// R2-D - redial: the row carries everything the outgoing call needs
    /// (conversation id + denormalized peer + voice/video kind), so no
    /// conversation fetch is required. Missing engine → honest toast.
    private func redial(_ row: CallLogEntry) {
        guard ownerEpoch == session.sessionGeneration, redialBusyId == nil else { return }
        guard let engine = session.callEngine else {
            session.toasts.show("Calls aren't ready yet - try again in a moment")
            return
        }
        PulseHaptics.tap()
        redialBusyId = row.id
        let peer = CallPeer(id: row.peerId, name: row.peerName, color: row.peerColor, avatar: row.peerAvatar)
        engine.startOutgoing(to: peer, conversationId: row.conversationId, kind: CallKind(wireValue: row.kind))
        // The overlay owns the call from here; clear the spinner either way.
        let epoch = session.sessionGeneration
        Task { @MainActor in
            try? await Task.sleep(nanoseconds: 1_200_000_000)
            if session.sessionGeneration == epoch, redialBusyId == row.id { redialBusyId = nil }
        }
    }
}

private struct CallHistoryRow: View {
    let row: CallLogEntry
    var redialBusy: Bool = false
    /// R2-D - reopen the chat (web calls-page row tap parity).
    var onOpen: () -> Void = {}
    /// R2-D - place a fresh outgoing call to the row's peer.
    var onRedial: () -> Void = {}

    var body: some View {
        HStack(spacing: 8) {
            Button(action: onOpen) {
                HStack(spacing: 12) {
                    ZStack {
                        Circle()
                            .fill(PulseTheme.emberGlowTop.opacity(0.14))
                            .frame(width: 40, height: 40)
                        Text(initials)
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundStyle(PulseTheme.emberGlowTop)
                    }
                    .accessibilityHidden(true)
                    VStack(alignment: .leading, spacing: 2) {
                        Text(row.peerName)
                            .font(.system(size: 15, weight: .medium))
                            .lineLimit(1)
                        Label(label, systemImage: directionIcon)
                            .font(.system(size: 12))
                            .foregroundStyle(tint)
                    }
                    Spacer(minLength: 0)
                }
                .frame(minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("\(row.peerName), \(label)")

            if row.peerId.isEmpty {
                Image(systemName: "phone")
                    .font(.system(size: 13))
                    .foregroundStyle(.secondary)
                    .accessibilityHidden(true)
            } else {
                Button(action: onRedial) {
                    Group {
                        if redialBusy {
                            ProgressView().tint(PulseTheme.emberGlowTop).controlSize(.small)
                        } else {
                            Image(systemName: "phone.arrow.up.right.fill")
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(PulseTheme.emberGlowTop)
                        }
                    }
                    .frame(width: 44, height: 44)
                    .background(Circle().fill(PulseTheme.emberGlowTop.opacity(0.12)))
                }
                .buttonStyle(.borderless)
                .disabled(redialBusy)
                .accessibilityLabel(redialBusy ? "Starting call" : "Redial \(row.peerName)")
            }
        }
        .padding(.vertical, 2)
        .accessibilityElement(children: .contain)
    }

    private var initials: String {
        let parts = row.peerName.trimmingCharacters(in: .whitespaces).split(separator: " ")
        let joined = parts.prefix(2).compactMap { $0.first }.map { String($0).uppercased() }.joined()
        return joined.isEmpty ? "?" : joined
    }

    /// The 8 directive cases → (icon, label, tint).
    private var directionIcon: String {
        switch (row.outgoing, row.status) {
        case (true, "completed"): return "arrow.up.right"
        case (true, "declined"): return "arrow.up.right"
        case (true, _): return "arrow.up.right"
        case (false, "missed"): return "arrow.down.right"
        case (false, _): return "arrow.down.right"
        }
    }

    private var label: String {
        let duration = formatCallDuration(row.durationSec)
        switch (row.outgoing, row.status) {
        case (true, "completed"):
            return duration.isEmpty ? "Outgoing" : "Outgoing · \(duration)"
        case (true, "declined"):
            return "Declined"
        case (true, _):
            return "No answer"
        case (false, "completed"):
            return duration.isEmpty ? "Incoming" : "Incoming · \(duration)"
        case (false, "declined"):
            return "Declined"
        case (false, _):
            return "Missed"
        }
    }

    private var tint: Color {
        switch row.status {
        case "completed": return PulseTheme.emberOnline
        default: return Color(red: 0.88, green: 0.11, blue: 0.28)
        }
    }
}

/// m:ss / h:mm:ss - the same shape the overlay ticks with.
func formatCallDuration(_ totalSec: Int) -> String {
    let s = max(0, totalSec)
    let hours = s / 3600
    let minutes = (s % 3600) / 60
    let seconds = s % 60
    if hours > 0 {
        return String(format: "%d:%02d:%02d", hours, minutes, seconds)
    }
    return String(format: "%d:%02d", minutes, seconds)
}
