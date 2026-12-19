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
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var stronger
    @Environment(\.colorSchemeContrast) private var contrast
    private var soft: Bool { theme == .glass }
    private var actionInk: Color {
        if soft { return PulseSoftSurface.accent }
        return theme.seasonalAppearance != nil ? PulseTheme.readingSeasonAction : .primary
    }
    private var quietInk: Color { soft ? PulseSoftSurface.quiet : .secondary }
    private var ownsVisibleHistory: Bool {
        guard let store = session.store, ownerEpoch == session.sessionGeneration else { return false }
        return session.ownsSignedRoomRead(session.api, generation: session.sessionGeneration, store: store)
    }
    private var visibleRows: [CallLogEntry] { ownsVisibleHistory ? rows : [] }
    private var displayedError: String? {
        if !ownsVisibleHistory && !loading {
            return loadError ?? "The current session couldn’t confirm your call history."
        }
        return loadError
    }
    /// R2-D - web calls-page.tsx `onOpenConversation(item.conversationId)`
    /// parity: the consumer closes the sheet and routes into the chat.
    var onOpenConversation: ((String) -> Void)? = nil
    var embedded = false

    @State private var loading = true
    @State private var confirmed = false
    @State private var refreshTicket = UUID()
    @State private var ownerEpoch: UUID?
    @State private var rows: [CallLogEntry] = []
    @State private var loadError: String?
    @State private var redialBusyId: String?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    if embedded {
                        Text("Calls")
                            .font(.largeTitle.weight(.semibold))
                            .foregroundStyle(soft ? PulseSoftSurface.ink : Color.primary)
                            .accessibilityAddTraits(.isHeader)
                    }
                    if ownerEpoch != session.sessionGeneration {
                        ProgressView("Loading calls…")
                    } else {
                        directHistory
                        if session.usesGoRealtime {
                            GroupCallHistorySection(session: session, onOpenRoom: onOpenConversation)
                                .id(session.sessionGeneration)
                        }
                    }
                }
                .frame(maxWidth: 560, alignment: .leading)
                .padding(.horizontal, 20)
                .padding(.top, embedded ? 16 : 12)
                .padding(.bottom, 28)
                .frame(maxWidth: .infinity, alignment: .top)
            }
            .foregroundStyle(soft ? PulseSoftSurface.ink : Color.primary)
            .tint(actionInk)
            .background {
                if soft {
                    PulseSoftSurface.floor.ignoresSafeArea()
                } else {
                    Color.clear.seasonalSubpage(adaptiveInk: true)
                }
            }
            .navigationTitle(embedded ? "" : "Calls")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar(embedded ? .hidden : .visible, for: .navigationBar)
            .toolbar {
                if !embedded {
                    ToolbarItem(placement: .cancellationAction) { Button("Done") { dismiss() } }
                }
            }
            .refreshable { await refresh() }
            .task(id: session.sessionGeneration) { await refresh() }
        }
    }

    private var directHistory: some View {
        let visible = visibleRows
        return VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 8) {
                Text("Direct calls").font(.headline).accessibilityAddTraits(.isHeader)
                Spacer(minLength: 5)
                refreshButton
            }
            if let displayedError {
                VStack(alignment: .leading, spacing: 4) {
                    Text(visible.isEmpty ? "Couldn’t load direct calls" : "Showing saved call history")
                        .font(.subheadline.weight(.semibold))
                    Text(displayedError).font(.footnote).foregroundStyle(quietInk)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(12)
                .background(soft ? PulseSoftSurface.control : PulseTheme.glassFill,
                            in: RoundedRectangle(cornerRadius: 14))
            }
            if visible.isEmpty && (loading || (displayedError == nil && !confirmed)) {
                ProgressView("Loading direct calls…").font(.subheadline).padding(12)
            } else if visible.isEmpty && displayedError == nil && confirmed {
                HStack(spacing: 9) {
                    ChatInk.call.glyph(18)
                    Text("No direct calls yet").font(.subheadline)
                }
                .foregroundStyle(quietInk)
                .padding(12)
            }
            if !visible.isEmpty {
                LazyVStack(spacing: 0) {
                    ForEach(visible) { row in
                        if row.id != visible.first?.id {
                            Divider().overlay(soft ? PulseSoftSurface.stroke : Color.clear)
                                .padding(.leading, 62)
                        }
                        CallHistoryRow(
                            row: row,
                            redialBusy: redialBusyId == row.id,
                            redialDisabled: redialBusyId != nil,
                            onOpen: onOpenConversation.map { open in
                                {
                                    guard visibleRows.contains(where: { $0.id == row.id }) else { return }
                                    PulseHaptics.tap()
                                    open(row.conversationId)
                                }
                            },
                            onRedial: { redial(row) }
                        )
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(soft ? PulseSoftSurface.panel : PulseTheme.readingSeasonField,
                            in: RoundedRectangle(cornerRadius: 18))
                .overlay {
                    if stronger || contrast == .increased {
                        RoundedRectangle(cornerRadius: 18)
                            .strokeBorder(soft ? PulseSoftSurface.strongStroke : Color.primary.opacity(0.65))
                            .allowsHitTesting(false)
                    }
                }
            }
        }
    }

    private var refreshButton: some View {
        Button {
            Task { await refresh() }
        } label: {
            HStack(spacing: 5) {
                if loading {
                    ProgressView().controlSize(.small).accessibilityHidden(true)
                } else {
                    ChatInk.retry.glyph(18)
                }
                if displayedError != nil { Text("Retry").font(.footnote.weight(.semibold)) }
            }
            .foregroundStyle(actionInk)
            .padding(.horizontal, displayedError == nil ? 0 : 8)
            .frame(minWidth: 44, minHeight: 44)
            .background(soft ? PulseSoftSurface.control : PulseTheme.glassFill, in: RoundedRectangle(cornerRadius: 13))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(loading)
        .accessibilityLabel(loading ? "Refreshing direct calls" :
            displayedError != nil ? "Retry direct calls" : "Refresh direct calls")
        .accessibilityIdentifier("calls.direct.refresh")
    }

    /// Cache first (instant paint), then the server (truth) - the store
    /// prunes rows the endpoint no longer lists.
    @MainActor private func refresh() async {
        let epoch = session.sessionGeneration, ticket = UUID()
        if ownerEpoch != epoch {
            rows = []; loadError = nil; redialBusyId = nil; confirmed = false
            ownerEpoch = epoch
        }
        refreshTicket = ticket
        loading = true
        defer { if refreshTicket == ticket { loading = false } }
        guard let viewer = session.viewer, let store = session.store else {
            confirmed = false
            rows = []
            loadError = "Sign in again to view your call history."
            return
        }
        let client = session.api
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else {
            confirmed = false
            rows = []
            loadError = "The current session couldn’t confirm your call history."
            return
        }
        if let cached = try? store.callLog(), !cached.isEmpty {
            rows = cached
        }
        do {
            let items = try await client.callHistory(userId: viewer.id)
            guard !Task.isCancelled, refreshTicket == ticket,
                  session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            try store.syncCallLog(from: items)
            rows = try store.callLog()
            confirmed = true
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
        guard ownerEpoch == session.sessionGeneration, redialBusyId == nil, !row.peerId.isEmpty,
              visibleRows.contains(where: { $0.id == row.id }) else { return }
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
        VStack(alignment: .leading, spacing: 10) {
            Text("Group calls").font(.headline).accessibilityAddTraits(.isHeader)
            Button(expanded ? "Hide group call history" : "Show group call history") {
                expanded.toggle()
                page = nil
                error = nil
                selected = nil
                path = [nil]
            }.frame(minHeight: 44)
              .accessibilityValue(expanded ? "Expanded" : "Collapsed")
            if request.active {
                if let error {
                    Text(error).font(.footnote).foregroundStyle(PulseTheme.textSecondary)
                    Button {
                        restart()
                    } label: {
                        Text("Retry group calls").frame(minWidth: 44, minHeight: 44)
                            .contentShape(Rectangle())
                    }
                } else if let available {
                    if available.items.isEmpty {
                        Text(path.count == 1 ? "No group calls joined in the last 90 days." : "No more group calls.")
                            .foregroundStyle(PulseTheme.textSecondary)
                    }
                    ForEach(available.items) { row in
                        let label = VStack(alignment: .leading, spacing: 3) {
                            Text(row.name).font(.body.weight(.medium))
                            Text(row.kind == "video" ? "Video · Joined" : "Voice · Joined")
                                .font(.footnote).foregroundStyle(.secondary)
                            if let joined = row.joinedDate {
                                Text(joined, format: .dateTime.month().day().year().hour().minute())
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                        }
                        .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                        .contentShape(Rectangle())
                        if onOpenRoom != nil {
                            Button { selected = row } label: { label }
                                .buttonStyle(.plain)
                                .disabled(selected != nil)
                                .accessibilityHint("Opens the group chat")
                        } else {
                            label.accessibilityElement(children: .combine)
                        }
                    }
                    let actions = ViewThatFits(in: .horizontal) {
                        HStack(spacing: 16) { pagination(available.nextCursor) }
                            .fixedSize(horizontal: true, vertical: false)
                        VStack(alignment: .leading) { pagination(available.nextCursor) }
                    }
                    actions.disabled(selected != nil)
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

    @ViewBuilder private func pagination(_ next: String?) -> some View {
        if path.count > 1 {
            Button("Newer") { page = nil; path.removeLast() }.frame(minHeight: 44)
        }
        if let next {
            Button("Older") { page = nil; path.append(next) }.frame(minHeight: 44)
        }
        Button("Refresh") { restart() }.frame(minHeight: 44)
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
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    private var soft: Bool { theme == .glass }
    private var accent: Color {
        if soft { return PulseSoftSurface.accent }
        return theme.seasonalAppearance != nil ? PulseTheme.readingSeasonAction : .primary
    }
    private var quiet: Color { soft ? PulseSoftSurface.quiet : .secondary }

    let row: CallLogEntry
    let redialBusy: Bool
    let redialDisabled: Bool
    let onOpen: (() -> Void)?
    let onRedial: () -> Void

    var body: some View {
        let stack = textSize >= .xxLarge
        let layout = stack ? AnyLayout(VStackLayout(alignment: .leading, spacing: 5))
            : AnyLayout(HStackLayout(spacing: 8))
        layout {
            if let onOpen, !row.conversationId.isEmpty {
                Button(action: onOpen) { identity }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Open chat with \(peerName)")
                    .accessibilityValue(accessibilityDetail)
            } else {
                identity.accessibilityElement(children: .ignore)
                    .accessibilityLabel(peerName)
                    .accessibilityValue(accessibilityDetail)
            }
            if !row.peerId.isEmpty {
                Button(action: onRedial) {
                    HStack(spacing: 6) {
                        if redialBusy { ProgressView().tint(accent).controlSize(.small).accessibilityHidden(true) }
                        else { (video ? ChatInk.video : ChatInk.call).glyph(18) }
                        if stack { Text(redialBusy ? "Starting call…" : "Redial").font(.footnote.weight(.semibold)) }
                    }
                    .foregroundStyle(accent)
                    .padding(.horizontal, stack ? 8 : 0)
                    .frame(minWidth: 44, minHeight: 44)
                    .background(soft ? PulseSoftSurface.control : PulseTheme.glassFill,
                                in: RoundedRectangle(cornerRadius: 13))
                    .overlay {
                        if raised || contrast == .increased {
                            RoundedRectangle(cornerRadius: 13)
                                .strokeBorder(soft ? PulseSoftSurface.strongStroke : accent.opacity(0.68))
                                .allowsHitTesting(false)
                        }
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .disabled(redialDisabled)
                .accessibilityLabel(redialBusy ? "Starting call to \(peerName)" :
                    "Redial \(peerName), \(video ? "video call" : "voice call")")
                .accessibilityHint(redialBusy ? "" : "Starts a new call")
                .accessibilityIdentifier("calls.direct.redial.\(row.id)")
            }
        }
        .padding(.vertical, 7)
        .padding(.horizontal, 12)
        .accessibilityElement(children: .contain)
    }

    private var identity: some View {
        HStack(spacing: 10) {
            Circle()
                .fill(soft ? PulseSoftSurface.control : PulseTheme.glassFill)
                .frame(width: 40, height: 40)
                .overlay {
                    Text(PulseFormat.initials(of: peerName))
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(accent)
                }
                .accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 3) {
                Text(peerName).font(.body.weight(.medium)).fixedSize(horizontal: false, vertical: true)
                Text(status).font(.footnote).foregroundStyle(statusInk)
                if let details { Text(details).font(.caption).foregroundStyle(quiet) }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
        .contentShape(Rectangle())
    }

    private var video: Bool { row.kind == "video" }

    private var peerName: String {
        let name = row.peerName.trimmingCharacters(in: .whitespacesAndNewlines)
        return name.isEmpty ? "Unknown caller" : name
    }

    private var status: String {
        let verb: String
        switch row.status {
        case "completed": verb = row.outgoing ? "Outgoing" : "Incoming"
        case "declined": verb = "Declined"
        case "missed": verb = row.outgoing ? "No answer" : "Missed"
        default: verb = row.outgoing ? "Outgoing" : "Incoming"
        }
        return verb + (video ? " · Video" : " · Voice")
    }

    private var details: String? {
        let date = PulseFormat.date(row.startedAt).map {
            $0.formatted(date: .abbreviated, time: .shortened)
        }
        let duration = row.status == "completed" && row.durationSec > 0 ? formatCallDuration(row.durationSec) : nil
        let pieces = [date, duration].compactMap { $0 }
        return pieces.isEmpty ? nil : pieces.joined(separator: " · ")
    }

    private var accessibilityDetail: String {
        [status, details].compactMap { $0 }.joined(separator: ", ")
    }

    private var statusInk: Color {
        guard row.status == "missed" || row.status == "declined" else { return quiet }
        return soft ? PulseSoftSurface.failure : quiet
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
