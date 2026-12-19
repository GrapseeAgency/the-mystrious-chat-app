import SwiftUI

/// Owned multi-target forwarding. Local acceptance means queued, not delivered;
/// the durable outbox sends the complete content/media/payload envelope.
@MainActor
struct ForwardSheet: View {
    let source: WireChatMessage
    @ObservedObject var session: PulseSession
    var onFinished: () -> Void = {}

    enum Phase: Equatable { case loading, loaded, failed(String) }

    @State private var conversations: [WireConversationSummary] = []
    @State private var selected: Set<String> = []
    @State private var query = ""
    @FocusState private var searchFocused: Bool
    @State private var phase: Phase = .loading
    @State private var sending = false
    @State private var errorText: String?
    private struct ForwardScope: Equatable {
        let signed: PulseProfileSignedScope
        let store: ObjectIdentifier
    }
    @State private var reviewed: ForwardScope?
    @State private var loadRevision = UUID()
    @State private var reloadToken = UUID()
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var seasonal: Bool { botanicalTheme.usesSeasonalChatChrome }
    private var accent: Color { seasonal ? PulseTheme.readingSeasonAction : PulseSoftSurface.accent }
    private var fieldFill: Color { seasonal ? PulseTheme.readingSeasonField : PulseSoftSurface.panel }
    private var ink: Color { seasonal ? PulseTheme.titleOnPanel : PulseSoftSurface.ink }
    private var quiet: Color { seasonal ? PulseTheme.textSecondary : PulseSoftSurface.quiet }
    private var mayQueue: Bool { !selected.isEmpty && !sending && source.mask == nil && reviewed != nil && reviewed == currentScope() }

    @MainActor private func currentScope() -> ForwardScope? {
        guard session.ready, session.isForeground, let store = session.store,
              let signed = PulseProfileSignedScope(session.sessionGeneration, session.api,
                                                   viewer: session.viewer?.id, subject: source.conversationId) else { return nil }
        return ForwardScope(signed: signed, store: ObjectIdentifier(store))
    }

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                if source.mask != nil {
                    Label {
                        Text("Masked messages stay in their original conversation.")
                    } icon: { ChatInk.lock.glyph(18) }
                    .font(.footnote).foregroundStyle(quiet).padding(ChatMeasure.gutter)
                } else {
                    searchField
                    content
                }
            }
            .safeAreaInset(edge: .bottom, spacing: 0) {
                if source.mask == nil, phase == .loaded || errorText != nil { forwardFooter }
            }
            .seasonalSubpage(adaptiveInk: true)
            .navigationTitle("Forward")
            .navigationBarTitleDisplayMode(.inline)
            .toolbarBackground(fieldFill, for: .navigationBar)
            .toolbarBackground(.visible, for: .navigationBar)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
            }
        }
        .tint(accent)
        .presentationDetents([.large])
        .presentationDragIndicator(.visible)
        .task(id: reloadToken) {
            guard source.mask == nil else { return }
            if reviewed == nil { reviewed = currentScope() }
            await load()
        }
        .onChange(of: session.sessionGeneration) { _ in dismiss() }
        .onChange(of: session.api.baseURL) { _ in dismiss() }
    }

    // content

    private var forwardFooter: some View {
        ChatSheetFooter {
            VStack(alignment: .leading, spacing: 5) {
                if let errorText {
                    Text(errorText).font(.footnote).foregroundStyle(quiet)
                        .fixedSize(horizontal: false, vertical: true)
                        .accessibilityIdentifier("native-forward-notice")
                }
                if case .loaded = phase {
                    ChatSheetActionRail {
                        Text(selected.isEmpty ? "Choose destination chats" : "\(selected.count) selected")
                            .font(.footnote.weight(.medium)).foregroundStyle(quiet)
                            .accessibilityIdentifier("native-forward-selection")
                        Button {
                            searchFocused = false
                            send()
                            PulseHaptics.tap()
                        } label: {
                            ChatSheetActionLabel(title: sending ? "Queuing…" : "Queue forward", mark: .forward, emphasis: .primary)
                        }
                        .buttonStyle(.plain)
                        .disabled(!mayQueue)
                        .accessibilityIdentifier("native-forward-send")
                    }
                }
            }
        }
    }

    private var searchField: some View {
        HStack(spacing: 6) {
            ChatInk.search.glyph(16).foregroundStyle(quiet)
            TextField("Search chats", text: $query)
                .font(.subheadline)
                .foregroundStyle(ink)
                .autocorrectionDisabled()
                .focused($searchFocused)
                .accessibilityIdentifier("native-forward-search")
            if !query.isEmpty {
                Button { query = "" } label: {
                    ChatInk.close.glyph(14).foregroundStyle(quiet)
                        .frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Clear search")
            }
        }
        .padding(.leading, 12)
        .padding(.trailing, query.isEmpty ? 12 : 0)
        .frame(minHeight: 46)
        .background(fieldFill, in: RoundedRectangle(cornerRadius: 14))
        .overlay {
            RoundedRectangle(cornerRadius: 14)
                .strokeBorder(searchFocused ? PulseSoftSurface.strongStroke : PulseSoftSurface.stroke)
                .allowsHitTesting(false)
        }
        .padding(.horizontal, ChatMeasure.gutter)
        .padding(.vertical, 7)
    }

    @ViewBuilder
    private var content: some View {
        switch phase {
        case .loading:
            ProgressView("Loading chats…")
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        case .failed(let message):
            VStack(spacing: 10) {
                Image(systemName: "wifi.exclamationmark")
                    .font(.system(size: 26, weight: .light))
                    .foregroundStyle(.secondary)
                Text(message)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                Button { reloadToken = UUID() } label: {
                    ChatSheetActionLabel(title: "Retry", mark: .retry)
                }.buttonStyle(.plain)
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        case .loaded:
            ScrollView {
                LazyVStack(spacing: 0) {
                    ForEach(filtered, id: \.id) { conversation in
                        row(conversation)
                    }
                    if filtered.isEmpty {
                        VStack(spacing: 6) {
                            ChatInk.search.glyph(22).foregroundStyle(accent)
                            Text(query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
                                 ? "No destination chats available" : "No chats match")
                                .font(.footnote).foregroundStyle(quiet)
                        }
                        .frame(maxWidth: .infinity).padding(.top, 26)
                    }
                }.padding(.horizontal, ChatMeasure.gutter)
            }
            .scrollDismissesKeyboard(.interactively)
        }
    }

    private func row(_ conversation: WireConversationSummary) -> some View {
        let isSelected = selected.contains(conversation.id)
        return Button {
            PulseHaptics.tap()
            if isSelected {
                selected.remove(conversation.id)
            } else {
                selected.insert(conversation.id)
            }
        } label: {
            HStack(spacing: 12) {
                RowAvatar(
                    name: title(conversation),
                    colorName: conversation.members.first(where: { $0.id != session.viewer?.id })?.color,
                    photoPath: conversation.photo,
                    size: 42,
                    groupID: conversation.isGroup ? conversation.id : nil,
                )
                VStack(alignment: .leading, spacing: 2) {
                    Text(title(conversation))
                        .font(.subheadline.weight(.semibold))
                        .foregroundStyle(ink)
                        .fixedSize(horizontal: false, vertical: true)
                    Text(subtitle(conversation))
                        .font(.footnote)
                        .foregroundStyle(quiet)
                        .fixedSize(horizontal: false, vertical: true)
                }
                Spacer(minLength: 8)
                ZStack {
                    Circle().strokeBorder(isSelected ? accent : quiet, lineWidth: 1)
                    if isSelected { ChatInk.sent.glyph(14).foregroundStyle(accent) }
                }
                .frame(width: 22, height: 22)
                .accessibilityHidden(true)
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
            .background {
                if isSelected {
                    RoundedRectangle(cornerRadius: 13).fill(seasonal ? accent.opacity(0.12) : PulseSoftSurface.selected)
                }
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(sending)
        .accessibilityLabel(title(conversation))
        .accessibilityHint(Text(subtitle(conversation)))
        .accessibilityAddTraits(isSelected ? .isSelected : [])
    }

    // helpers

    private var filtered: [WireConversationSummary] {
        let needle = query.trimmingCharacters(in: .whitespaces).lowercased()
        guard !needle.isEmpty else { return conversations }
        return conversations.filter { conversation in
            if let name = conversation.name, name.lowercased().contains(needle) { return true }
            return conversation.members.contains { $0.name.lowercased().contains(needle) }
        }
    }

    private func title(_ conversation: WireConversationSummary) -> String {
        conversation.name
            ?? conversation.members.first(where: { $0.id != session.viewer?.id })?.name
            ?? conversation.members.first?.name
            ?? "Conversation"
    }

    private func subtitle(_ conversation: WireConversationSummary) -> String {
        if conversation.isGroup {
            return "\(conversation.members.count) members"
        }
        return "Direct message"
    }

    @MainActor private func load() async {
        guard !Task.isCancelled, let reviewed, reviewed == currentScope(), let store = session.store else { return }
        let owner = reviewed.signed.owner, api = session.api, ticket = UUID()
        loadRevision = ticket
        let request = store.beginConversationSnapshot()
        if conversations.isEmpty, let cached = try? store.cachedConversations() {
            conversations = cached.compactMap { row in
                guard let raw = row.wireJson?.data(using: .utf8), let wire = try? JSONDecoder().decode(WireConversationSummary.self, from: raw),
                      wire.members.contains(where: { $0.id == owner }) else { return nil }
                return wire
            }
        }
        phase = conversations.isEmpty ? .loading : .loaded
        do {
            let rows = try await api.conversations()
            try Task.checkCancellation()
            guard !Task.isCancelled, reviewed == currentScope(), loadRevision == ticket else { return }
            _ = try session.commitInboxSnapshot(rows, request: request, client: api, epoch: reviewed.signed.epoch, store: store)
            // If a more recent inbox already committed, use that projection.
            if let cached = try? store.cachedConversations() {
                conversations = cached.compactMap { row in
                    guard let raw = row.wireJson, let summary = try? JSONDecoder().decode(WireConversationSummary.self, from: Data(raw.utf8)),
                          summary.members.contains(where: { $0.id == owner }) else { return nil }
                    return summary
                }
            }
            selected.formIntersection(Set(conversations.map(\.id)))
            phase = .loaded
        } catch is CancellationError { return } catch {
            guard !Task.isCancelled, reviewed == currentScope(), loadRevision == ticket else { return }
            if conversations.isEmpty { phase = .failed(RoomViewModel.describe(error)) }
            else { phase = .loaded; errorText = "Showing saved chats. Forwards will remain queued until delivery is confirmed." }
        }
    }

    /// Commit each independent target before reporting it queued. Failed targets
    /// remain selected; retries never resend targets already accepted into storage.
    @MainActor private func send() {
        guard source.mask == nil, !sending, !selected.isEmpty, let reviewed, reviewed == currentScope(),
              let viewer = session.viewer, let store = session.store else { return }
        if let rootId = source.parentId, session.threadAccessDenied(rootId: rootId) {
            errorText = "This thread is unavailable. Nothing was forwarded."
            return
        }
        let targets = conversations.filter { selected.contains($0.id) && $0.members.contains(where: { $0.id == viewer.id }) }
        guard !targets.isEmpty else { errorText = "Reload the destination chats before forwarding."; return }
        sending = true; errorText = nil
        defer { sending = false }
        var queued = 0
        var failure: String?
        // No suspension between owner validation and these local commits. Only the
        // account-owned outbox performs HTTP and it keeps each operation's identity.
        for target in targets {
            do {
                _ = try PulseForwardDelivery.enqueue(source: source, targetId: target.id, viewer: viewer, store: store)
                selected.remove(target.id)
                queued += 1
            } catch { failure = RoomViewModel.describe(error) }
        }
        if queued > 0 {
            session.outbox?.reloadPending()
            session.flushOutbox()
            session.toasts.show("Forward queued for \(queued) chat\(queued == 1 ? "" : "s")")
        }
        if selected.isEmpty { dismiss(); onFinished() }
        else { errorText = "\(selected.count) weren't queued. \(failure ?? "Reload the destination chats and retry.")" }
    }
}
