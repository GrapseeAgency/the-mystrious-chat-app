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
    var embedded = false

    @State private var loading = true
    @State private var refreshTicket = UUID()
    @State private var ownerEpoch: UUID?
    @State private var rows: [CallLogEntry] = []
    @State private var loadError: String?
    @State private var redialBusyId: String?

    var body: some View {
        NavigationStack {
            Group {
                if ownerEpoch != session.sessionGeneration {
                    ProgressView("Loading calls…").tint(PulseTheme.emberGlowTop)
                } else {
                    List {
                        if session.usesGoRealtime {
                            GroupCallHistorySection(session: session, onOpenRoom: onOpenConversation)
                                .id(session.sessionGeneration)
                        }
                        if let loadError {
                            Text(loadError).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                            Button("Retry direct calls") { Task { await refresh() } }
                        } else if rows.isEmpty {
                            if loading {
                                ProgressView("Loading direct calls…")
                            } else {
                                Text("No direct calls yet").foregroundStyle(PulseTheme.textSecondary)
                            }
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
                if !embedded {
                    ToolbarItem(placement: .cancellationAction) { Button("Done") { dismiss() } }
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
        let client = session.api
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        do {
            let items = try await client.callHistory(userId: viewer.id)
            guard !Task.isCancelled, refreshTicket == ticket,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            try store.syncCallLog(from: items)
            rows = try store.callLog()
            loadError = nil
        } catch {
            guard !Task.isCancelled, refreshTicket == ticket,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            loadError = ChatsViewModel.describe(error)
        }
    }

    /// R2-D - redial: the row carries everything the outgoing call needs
    /// (conversation id + denormalized peer + voice/video kind), so no
    /// conversation fetch is required. Missing engine → honest toast.
    private func redial(_ row: CallLogEntry) {
        guard ownerEpoch == session.sessionGeneration, redialBusyId == nil, !row.peerId.isEmpty else { return }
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

private struct GroupCallHistorySection: View {
    @ObservedObject var session: PulseSession
    var onOpenRoom: ((String) -> Void)?
    @Environment(\.scenePhase) private var scenePhase
    @State private var expanded = false
    @State private var path: [String?] = [nil]
    @State private var page: PulseAPIClient.GroupCallHistoryPage?
    @State private var error: String?
    @State private var retry = UUID()
    @State private var selected: PulseAPIClient.GroupCallHistoryEntry?

    private struct Request: Equatable {
        let epoch: UUID
        let active: Bool
        let before: String?
        let retry: UUID
    }

    var body: some View {
        let request = Request(epoch: session.sessionGeneration, active: expanded && scenePhase == .active,
            before: path.last ?? nil, retry: retry)
        let available = request.active && page?.ownerId == session.viewer?.id ? page : nil
        Section("Group calls") {
            Button(expanded ? "Hide group call history" : "Show group call history") {
                expanded.toggle()
                page = nil
                error = nil
                selected = nil
                path = [nil]
            }
            if request.active {
                if let error {
                    Text(error).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                    Button("Retry group calls") { restart() }
                } else if let available {
                    if available.items.isEmpty {
                        Text(path.count == 1 ? "No group calls joined in the last 90 days." : "No more group calls.")
                            .foregroundStyle(PulseTheme.textSecondary)
                    }
                    ForEach(available.items) { row in
                        Button { selected = row } label: {
                            VStack(alignment: .leading, spacing: 4) {
                                Text(row.name).font(.body)
                                Text(row.kind == "video" ? "Video · Joined" : "Voice · Joined")
                                if let joined = row.joinedDate {
                                    Text(joined, format: .dateTime.month().day().year().hour().minute())
                                }
                            }
                            .foregroundStyle(PulseTheme.textSecondary)
                        }
                        .disabled(selected != nil || onOpenRoom == nil)
                    }
                    HStack {
                        if path.count > 1 {
                            Button("Newer") { page = nil; path.removeLast() }.buttonStyle(.borderless)
                        }
                        if let next = available.nextCursor {
                            Button("Older") { page = nil; path.append(next) }.buttonStyle(.borderless)
                        }
                        Spacer()
                        Button("Refresh") { restart() }.buttonStyle(.borderless)
                    }
                    .disabled(selected != nil)
                } else {
                    ProgressView("Loading group calls…")
                }
            }
        }
        .task(id: request) { await load(request) }
        .task(id: selected?.id) {
            guard let selected, request.active else { return }
            await open(selected, request: request)
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { page = nil; error = nil; selected = nil }
        }
    }

    @MainActor private func restart() {
        page = nil; error = nil; selected = nil; path = [nil]; retry = UUID()
    }

    @MainActor private func current(_ request: Request, owner: String) -> Bool {
        !Task.isCancelled && expanded && scenePhase == .active && session.sessionGeneration == request.epoch &&
            session.viewer?.id == owner && session.usesGoRealtime && (path.last ?? nil) == request.before && retry == request.retry
    }

    @MainActor private func load(_ request: Request) async {
        guard request.active, let owner = session.viewer?.id else { return }
        let api = session.api
        do {
            let result = try await api.groupCallHistory(before: request.before)
            guard current(request, owner: owner), result.ownerId == owner else { return }
            page = result
        } catch {
            guard current(request, owner: owner) else { return }
            self.error = "Could not load group call history."
        }
    }

    @MainActor private func open(_ row: PulseAPIClient.GroupCallHistoryEntry, request: Request) async {
        guard let owner = session.viewer?.id, let action = onOpenRoom else { return }
        let api = session.api
        do {
            _ = try await api.goGroupState(room: row.roomId)
            guard current(request, owner: owner), selected?.id == row.id else { return }
            selected = nil
            action(row.roomId)
        } catch {
            guard current(request, owner: owner), selected?.id == row.id else { return }
            selected = nil
            page = nil
            self.error = "This group could not be opened. Refresh to see your current history."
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
