import SwiftUI

// R2-D ITEM 1 - the DM info surface (web header-menu parity,
// chat-room.tsx:4108-4287: "Manage chat" covers DMs with the SAME privacy
// entries groups get). Compact sheet presented from the dmPartner toolbar
// branch of ChatRoomView:
//   • disappearing-message TTL presets (0 · 24h · 7d · 30d, wire :2153-2171)
//   • screen security - personal veil + room-wide switch (R2-B paths reused)
//   • notification mute presets (8h · 1w · always + unmute, wire :2421-2455)
//   • per-chat theme entry (ConvThemeSheet, R1-W2B F-FX-05)
//   • safety-number entry (SafetySheetView, Wave 6 F-CP-07)
// GROUP behavior is untouched - GroupInfoView keeps serving group rooms.

struct RoomInfoSheet: View {
    let conversation: WireConversationSummary
    let partner: WireConversationMember
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    /// R2-B parity - pushes the fresh room-wide veil flag back into the open
    /// room view model so the river re-veils without a refetch.
    var onDetailUpdated: ((WireConversationSummary) -> Void)? = nil

    @Environment(\.dismiss) private var dismiss

    enum Phase: Equatable { case loading, loaded, failed(String) }
    @State private var phase: Phase = .loading
    @State private var detail: WireConversationSummary?
    @State private var themeOpen = false
    @State private var safetyOpen = false
    @State private var surfaceEpoch: UUID?
    @State private var loadTicket = UUID()
    @State private var loadTask: Task<Void, Never>?
    @State private var mutationGate = PulseMutationGate()
    @State private var mutationTask: Task<Void, Never>?
    private var busy: Bool { mutationGate.isBusy }

    private var viewerId: String { session.viewer?.id ?? "" }

    /// The DM display name - partner name, "Saved messages" on self-chats
    /// (the summary name is nil for DMs on the wire).
    private var displayName: String {
        if conversation.isSelf == true { return "Saved messages" }
        return partner.name
    }

    var body: some View {
        NavigationStack {
            Group {
                switch phase {
                case .loading:
                    ProgressView("Loading chat info…").frame(maxWidth: .infinity, maxHeight: .infinity)
                case .failed(let message):
                    VStack(spacing: 10) {
                        Image(systemName: "wifi.exclamationmark")
                            .font(.system(size: 26, weight: .light))
                            .foregroundStyle(.secondary)
                        Text(message).font(.footnote).foregroundStyle(.secondary)
                        Button("Retry") { reloadDetail() }
                            .font(.footnote.weight(.semibold))
                    }
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                case .loaded:
                    if let detail {
                        content(detail)
                    }
                }
            }
            .seasonalSubpage()
            .navigationTitle("Chat info")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .onAppear { surfaceEpoch = session.sessionGeneration; reloadDetail() }
        .onDisappear { retireSurfaceWork() }
        .onChange(of: session.sessionGeneration) { _, _ in retireSurfaceWork(); dismiss() }
    }

    // data

    /// One quiet detail GET (GroupInfoView pattern): TTL, mute state and the
    /// room-wide veil flag all read from the fresh server truth.
    private func owns(_ epoch: UUID) -> Bool {
        !Task.isCancelled && surfaceEpoch == epoch && session.sessionGeneration == epoch
    }
    private func reloadDetail() {
        let epoch = session.sessionGeneration
        guard owns(epoch) else { return }
        loadTask?.cancel(); loadTicket = UUID()
        loadTask = Task { @MainActor in
            guard owns(epoch) else { return }
            await load()
        }
    }
    private func load() async {
        let epoch = session.sessionGeneration, client = session.api, owner = viewerId, ticket = UUID()
        guard owns(epoch), !owner.isEmpty, prefs.viewer?.id == owner, client.userId == owner,
              PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else { return }
        let privacyRead = prefs.screenPrivacyRead(conversationId: conversation.id)
        loadTicket = ticket
        phase = detail == nil ? .loading : phase
        do {
            let fresh = try await client.conversationDetail(id: conversation.id, userId: owner)
            guard owns(epoch), prefs.viewer?.id == owner, loadTicket == ticket else { return }
            try acceptDetail(fresh)
            if let privacyRead, let mine = fresh.myScreenPrivacy { prefs.adoptServerScreenPrivacy(privacyRead, on: mine) }
            phase = .loaded
        } catch {
            guard owns(epoch), prefs.viewer?.id == owner, loadTicket == ticket else { return }
            if detail == nil { phase = .failed(RoomViewModel.describe(error)) }
        }
    }
    private func acceptDetail(_ fresh: WireConversationSummary) throws {
        guard fresh.id == conversation.id else {
            throw PulseAPIClient.Failure(kind: .server, message: "The response did not match this chat. Refresh chat info.")
        }
        detail = fresh
        onDetailUpdated?(fresh)
    }
    private func retireSurfaceWork() {
        surfaceEpoch = nil; loadTicket = UUID()
        loadTask?.cancel(); loadTask = nil
        mutationGate.cancel(); mutationTask?.cancel(); mutationTask = nil
    }

    // content

    private func content(_ detail: WireConversationSummary) -> some View {
        List {
            if partner.id != viewerId && detail.isSelf != true {
                AnuxeveDmDeletionSection(session:session,room:conversation.id)
            }
            Section {
                HStack(spacing: 12) {
                    RowAvatar(
                        name: partner.name,
                        colorName: partner.color,
                        photoPath: partner.avatar,
                        size: 56,
                    )
                    VStack(alignment: .leading, spacing: 3) {
                        Text(displayName)
                            .font(.headline)
                            .lineLimit(1)
                        if partner.id == viewerId {
                            Text("You")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        } else if let handle = partner.username {
                            Text("@\(handle)")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                }
                .padding(.vertical, 2)
            }

            // disappearing messages (web header-menu TTL presets, chat-room
            // tsx:4223-4261 - Off · 24h · 7d · 30d) - the same ladder groups use.
            Section {
                ForEach(GroupInfoView.ttlPresets, id: \.seconds) { preset in
                    Button {
                        PulseHaptics.tap()
                        if let active = detail.ttlSeconds, preset.seconds != active {
                            setTtl(preset.seconds, reviewed: detail)
                        }
                    } label: {
                        HStack {
                            Label(preset.label, systemImage: "timer")
                            Spacer()
                            if detail.ttlSeconds == preset.seconds {
                                Image(systemName: "checkmark")
                                    .font(.caption.weight(.bold))
                                    .foregroundStyle(PulseTheme.emerald)
                            }
                        }
                    }
                    .disabled(detail.ttlSeconds == nil || detail.ttlRevision == nil || detail.ttlSeconds == preset.seconds)
                }
            } header: {
                Text("Disappearing messages")
            } footer: {
                Text("New messages vanish after the selected time.")
            }

            // R2-D - notification mute presets (web :2419-2455 parity:
            // 8h · 1w · always, unmute while active). The optimistic summary
            // helper rides the SAME setMuted route as the chats-list sheet.
            Section {
                if detail.isMutedNow {
                    Button {
                        setMuted(nil)
                    } label: {
                        Label("Unmute notifications", systemImage: "bell")
                    }
                    Text("Muted until \(PulseFormat.listStamp(detail.mutedUntil)).")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                } else {
                    mutePresetRow("Mute for 8 hours", preset: "8h")
                    mutePresetRow("Mute for 1 week", preset: "1w")
                    mutePresetRow("Mute always", preset: "always")
                }
            } header: {
                Text("Notifications")
            }

            // R2-D - screen security (the R2-B veil paths, reused verbatim
            // for DMs): the personal veil frosts MY view; the room-wide
            // switch frosts every member's view. Both OR inside the room.
            Section {
                Toggle(isOn: Binding(
                    get: { prefs.screenPrivacy[conversation.id] ?? true },
                    set: { setMyScreenPrivacy($0) },
                )) {
                    VStack(alignment: .leading, spacing: 2) {
                        Label("Screen security", systemImage: "eye.slash")
                            .font(.subheadline.weight(.medium))
                        Text("Hide this chat when the app is inactive or detects recording or mirroring")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
                .accessibilityLabel("Screen security for you")
                ScreenPrivacySyncNotice(prefs: prefs, room: conversation.id)
                if detail.isSelf != true {
                    Toggle(isOn: Binding(
                        get: { detail.screenPrivacy ?? false },
                        set: { next in
                            if let reviewed = detail.screenPrivacy { setRoomScreenPrivacy(next, reviewed: reviewed) }
                        },
                    )) {
                        VStack(alignment: .leading, spacing: 2) {
                            Label("Screen security for everyone", systemImage: "shield.lefthalf.filled")
                                .font(.subheadline.weight(.medium))
                            Text("Applies to every member of this chat")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .disabled(detail.screenPrivacy == nil || mutationGate.isBusy)
                    .accessibilityLabel("Screen security for everyone")
                }
            }

            // R2-D - theme + safety-number entries (web "Manage chat"
            // parity: the DM header menu reaches both).
            Section {
                Button {
                    PulseHaptics.tap()
                    themeOpen = true
                } label: {
                    Label("Chat theme", systemImage: "paintpalette")
                }
                Button {
                    PulseHaptics.tap()
                    safetyOpen = true
                } label: {
                    HStack {
                        Label("Safety number", systemImage: "shield.lefthalf.filled")
                        Spacer()
                        Image(systemName: "chevron.right")
                            .font(.caption.weight(.semibold))
                            .foregroundStyle(PulseTheme.textTertiary)
                    }
                }
            }
        }
        .listStyle(.insetGrouped)
        .disabled(busy)
        .sheet(isPresented: $themeOpen) {
            ConvThemeSheet(conversationId: conversation.id, session: session, prefs: prefs)
        }
        .sheet(isPresented: $safetyOpen) {
            SafetySheetView(session: session, peer: partner)
        }
    }

    private func mutePresetRow(_ label: String, preset: String) -> some View {
        Button {
            setMuted(preset)
        } label: {
            Label(label, systemImage: "bell.slash")
        }
    }

    // actions — claim synchronously and capture the original client/owner.
    private func mutate<Value: Sendable>(optimistic: () -> Void = {},
        request: @escaping @MainActor (PulseAPIClient, String) async throws -> Value,
        apply: @escaping @MainActor (Value) throws -> Void) {
        let epoch = session.sessionGeneration, client = session.api, owner = viewerId, store = session.store
        func signed() -> Bool { session.ownsSignedRoomRead(client, generation: epoch, store: store) }
        guard signed(), owns(epoch), !owner.isEmpty, prefs.viewer?.id == owner, client.userId == owner,
              PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL),
              let ticket = mutationGate.begin(owner: epoch, resource: conversation.id) else { return }
        loadTicket = UUID(); loadTask?.cancel()
        optimistic()
        mutationTask = Task { @MainActor in
            defer {
                if mutationGate.finish(ticket) { mutationTask = nil }
                // A cancelled/lost reply may still follow a committed write.
                if signed() { session.noteInboxChanged() }
            }
            do {
                guard signed(), owns(epoch), mutationGate.isCurrent(ticket, owner: epoch, resource: conversation.id) else { return }
                let result = try await request(client, owner)
                guard signed(), owns(epoch), prefs.viewer?.id == owner,
                      mutationGate.isCurrent(ticket, owner: epoch, resource: conversation.id) else { return }
                loadTicket = UUID()
                try apply(result)
            } catch {
                guard signed(), owns(epoch), mutationGate.isCurrent(ticket, owner: epoch, resource: conversation.id) else { return }
                session.toasts.show(RoomViewModel.describe(error))
                // Do not roll back to a possibly obsolete pre-request snapshot.
                detail = nil; phase = .loading
                reloadDetail()
            }
        }
    }

    private func setTtl(_ seconds: Int, reviewed: WireConversationSummary) {
        mutate(request: { api, owner in
            try await api.setDisappearingTtl(conversation.id, userId: owner, ttlSeconds: seconds, reviewed: reviewed)
        }, apply: { fresh in
            guard let applied = fresh.ttlSeconds else {
                throw PulseAPIClient.Failure(kind: .server, message: "Disappearing messages were not confirmed.")
            }
            try acceptDetail(fresh)
            session.toasts.show(applied == 0 ? "Disappearing messages off" :
                "New messages vanish after \(GroupInfoView.ttlLabel(applied).lowercased())")
        })
    }

    private func setMuted(_ preset: String?) {
        mutate(request: { api, owner in
            try await api.setMuted(conversationId: conversation.id, until: preset)
            return try await api.conversationDetail(id: conversation.id, userId: owner)
        }, apply: { fresh in
            try acceptDetail(fresh)
            session.toasts.show(fresh.isMutedNow ? "Notifications muted" : "Notifications unmuted")
        })
    }

    private func setMyScreenPrivacy(_ on: Bool) {
        guard surfaceEpoch == session.sessionGeneration, prefs.viewer?.id == viewerId else { return }
        prefs.setScreenPrivacy(conversationId: conversation.id, on: on)
    }

    private func setRoomScreenPrivacy(_ on: Bool, reviewed: Bool) {
        mutate(request: { api, _ in
            try await api.setReviewedRoomScreenPrivacy(conversation.id, expected: reviewed, on: on)
        }, apply: { fresh in
            try acceptDetail(fresh)
            session.toasts.show(fresh.screenPrivacy == true ? "Screen security on" : "Screen security off")
        })
    }
}


@MainActor
private struct AnuxeveDmDeletionSection: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scenePhase
    let room: String

    private struct Review {
        let id = UUID()
        let snapshot: AnuxeveDmDeletion
        let api: PulseAPIClient
        let epoch: UUID
        let store: PulseStore
    }

    @State private var receipt: Review?
    @State private var armed: Review?
    @State private var intent: Review?
    @State private var error: String?
    @State private var retry = 0

    var body: some View {
        if let shown = receipt, shown.snapshot.state == "active", owns(shown) {
            Section("Delete chat for both") {
                Text("Permanently removes the server chat history for both participants. Exported copies and already-delivered notifications cannot be recalled.")
                    .font(.caption).foregroundStyle(.secondary)
                if shown.snapshot.eligible != true {
                    Text(shown.snapshot.reason ?? "Deletion unavailable").font(.caption)
                } else if armed == nil {
                    Button("Review deletion", role: .destructive) {
                        if owns(shown), scenePhase == .active { armed = shown; error = nil }
                    }.disabled(intent != nil)
                } else {
                    Text("This cannot be undone.").foregroundStyle(.red)
                    Button("Cancel") { armed = nil }.disabled(intent != nil)
                    Button(intent == nil ? "Delete for both" : "Deleting…", role: .destructive) {
                        guard let armed, intent == nil, owns(armed), scenePhase == .active,
                              receipt?.snapshot == armed.snapshot else { return }
                        intent = armed
                    }.disabled(intent != nil)
                }
                if let error { Text(error).font(.caption).foregroundStyle(.red) }
            }
        } else if let error {
            Section { Text(error).font(.caption); Button("Retry") { retry += 1 } }
        }

        Color.clear.frame(height: 0).listRowInsets(EdgeInsets()).listRowBackground(Color.clear)
            .task(id: "\(session.sessionGeneration):\(session.api.baseURL.absoluteString):\(room):\(retry):\(intent != nil):\(scenePhase)") {
                guard scenePhase == .active else {
                    armed = nil
                    if intent == nil { receipt = nil }
                    return
                }
                guard intent == nil, let store = session.store else { return }
                let epoch = session.sessionGeneration, api = session.api
                func current() -> Bool {
                    !Task.isCancelled && scenePhase == .active && intent==nil &&
                        session.ownsSignedRoomRead(api, generation: epoch, store: store)
                }
                while current() {
                    do {
                        let next = try await api.anuxeveDmDeletion(room: room)
                        guard current() else { return }
                        if let next, next.state == "deleted" {
                            try session.acceptDmRetirement(next, epoch: epoch)
                            return
                        }
                        receipt = next.map { Review(snapshot: $0, api: api, epoch: epoch, store: store) }
                        error = nil
                        if armed?.snapshot != next || next?.eligible != true { armed = nil }
                    } catch {
                        guard current() else { return }
                        receipt = nil; armed = nil; self.error = "Deletion status unavailable."
                    }
                    do { try await Task.sleep(for: .seconds(15)) } catch { return }
                }
            }
            .task(id: intent?.id) {
                guard let action = intent else { return }
                defer {
                    if intent?.id == action.id { intent = nil; armed = nil }
                }
                guard owns(action), scenePhase == .active,armed?.id==action.id,
                      receipt?.snapshot==action.snapshot else { return }
                do {
                    let result = try await action.api.anuxeveDeleteDm(action.snapshot)
                    guard owns(action) else { return }
                    try session.acceptDmRetirement(result, epoch: action.epoch)
                } catch {
                    guard owns(action) else { return }
                    receipt = nil
                    self.error = (error as? PulseAPIClient.Failure)?.message ?? "Deletion not confirmed. Refresh before trying again."
                }
            }
            .onChange(of: session.sessionGeneration) { _, _ in
                receipt = nil; armed = nil; intent = nil; error = nil
            }
            .onChange(of:session.api.baseURL){_,_ in
                receipt=nil;armed=nil;intent=nil;error=nil
            }
    }

    private func owns(_ review: Review) -> Bool {
        !Task.isCancelled && review.snapshot.conversationId == room &&
            session.ownsSignedRoomRead(review.api, generation: review.epoch, store: review.store)
    }
}
