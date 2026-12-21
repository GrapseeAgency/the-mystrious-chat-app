import SwiftUI
import UIKit

/// These are scoped memberships in the viewer's actual inbox, not the
/// contact's global activity. iOS's incoming summaries do not distinguish
/// Spaces, so the contact card does not count a broadcast channel as one.
func roomInfoSharedGroupCount(inbox: [WireConversationSummary], viewer: String, partner: String) -> Int? {
    guard !viewer.isEmpty, !partner.isEmpty, viewer != partner else { return nil }
    let eligible = inbox.filter { room in
        room.isGroup && room.broadcastMode != true && room.isSelf != true &&
            room.members.contains { $0.id == viewer } && room.members.contains { $0.id == partner }
    }
    return Set(eligible.map(\.id)).count
}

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
    var roomModel: RoomViewModel? = nil
    var onDetailUpdated: ((WireConversationSummary) -> Void)? = nil
    var onOpenRoomTheme: (() -> Void)? = nil
    var onOpenBookmark: ((String) -> Void)? = nil

    @Environment(\.pulseBotanicalTheme) private var season
    @Environment(\.colorScheme) private var scheme
    @Environment(\.dynamicTypeSize) private var profileTextSize
    private var compactIdentityRhythm: Bool { !profileTextSize.isAccessibilitySize }
    private var seasonal: Bool { season.usesSeasonalChatChrome }
    private var contactInk: Color { seasonal ? .white : PulseSoftSurface.ink }
    private var contactQuiet: Color { seasonal ? .white.opacity(0.77) : PulseSoftSurface.quiet }
    private var contactAccent: Color { seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent }
    private var contactMaterial: Color { seasonal ? PulseTheme.emberChrome : PulseSoftSurface.panel }
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scenePhase

    enum Phase: Equatable { case loading, loaded, failed(String) }
    @State private var phase: Phase = .loading
    @State private var detail: WireConversationSummary?
    @State private var themeOpen = false
    @State private var safetyOpen = false
    @State private var bookmarkOpen = false
    @State private var privacySettingsOpen = false
    @State private var pendingBookmark: String?
    @State private var contactSafetyOpen = false
    @State private var targetRoomFromContact: WireConversationSummary?
    @State private var sharedGroups: Int?
    @State private var sharedGroupLease: ContinuousClock.Instant?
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

    private struct GroupCountScope: Hashable {
        let account: UUID
        let viewer: String
        let peer: String
        let gateway: URL
    }

    private var countScope: GroupCountScope? {
        guard scenePhase == .active, session.isForeground, !contactSafetyOpen, detail?.dmBlocked == false,
              detail?.isSelf != true, !partner.id.isEmpty, !viewerId.isEmpty, viewerId != partner.id else { return nil }
        return GroupCountScope(account: session.sessionGeneration, viewer: viewerId,
            peer: partner.id, gateway: session.api.baseURL)
    }

    private var verifiedGroupCount: Int? {
        guard countScope != nil, let sharedGroupLease, sharedGroupLease > ContinuousClock().now else { return nil }
        return sharedGroups
    }

    var body: some View {
        NavigationStack {
            // The two edge actions retain their full targets above the portrait.
            // Only the loaded, non-accessibility portrait can enter that quiet space.
            VStack(spacing: phase == .loaded && detail != nil && compactIdentityRhythm ? -6 : 0) {
                profileTopBar.zIndex(1)
                Group {
                    switch phase {
                    case .loading:
                        HStack(spacing: 9) {
                            if seasonal {
                                PulseSeasonImprint(theme: season, dark: true).frame(width: 24, height: 24)
                            } else {
                                ChatInk.pending.glyph(20)
                            }
                            Text("Loading chat info…").font(.body)
                        }
                        .accessibilityElement(children: .combine)
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                    case .failed(let message):
                        PulseRecoveryNotice(message: message, actionLabel: "Retry chat info", onAction: reloadDetail)
                            .padding().frame(maxWidth: .infinity, maxHeight: .infinity)
                    case .loaded:
                        if let detail {
                            content(detail)
                        }
                    }
                }
            }
            .background { PulseChatCanvas(.contact).ignoresSafeArea() }
            .fontDesign(.default)
            .foregroundStyle(contactInk)
            .tint(contactAccent)
            .environment(\.colorScheme, seasonal ? .dark : scheme)
            .toolbar(.hidden, for: .navigationBar)
            .sheet(isPresented: $bookmarkOpen, onDismiss: {
                let target = pendingBookmark
                pendingBookmark = nil
                if let target, owns(session.sessionGeneration) { onOpenBookmark?(target) }
            }) {
                SavedLibraryView(session: session, conversationId: conversation.id) { room, message in
                    guard room.id == conversation.id, owns(session.sessionGeneration) else { return }
                    pendingBookmark = message
                    bookmarkOpen = false
                }
            }
            .sheet(isPresented: $contactSafetyOpen, onDismiss: {
                let target = targetRoomFromContact
                targetRoomFromContact = nil
                detail = nil
                reloadDetail()
                if let target, owns(session.sessionGeneration) {
                    dismiss()
                    session.requestOpenRoom(target)
                }
            }) {
                NavigationStack {
                    UserPageView(initial: nil, userId: partner.id, session: session) { room in
                        targetRoomFromContact = room
                        contactSafetyOpen = false
                    }
                    .toolbar {
                        ToolbarItem(placement: .cancellationAction) {
                            Button("Close") { contactSafetyOpen = false }
                        }
                    }
                }
            }
        }
        .onAppear { surfaceEpoch = session.sessionGeneration; reloadDetail() }
        .task(id: countScope) {
            sharedGroups = nil
            sharedGroupLease = nil
            guard let scope = countScope else { return }
            await refreshSharedGroups(scope)
        }
        .onDisappear { retireSurfaceWork() }
        .onChange(of: session.sessionGeneration) { _, _ in retireSurfaceWork(); dismiss() }
    }

    private var profileTopBar: some View {
        HStack {
            Button { dismiss() } label: { ChatInk.back.medallion(ink: 17) }
                .buttonStyle(.plain)
                .accessibilityLabel("Back to chat")
                .accessibilityIdentifier("native-chat-contact-back")
            Spacer()
            if case .loaded = phase {
                Menu {
                    if onOpenBookmark != nil {
                        Button("Bookmarked messages", systemImage: "bookmark") { bookmarkOpen = true }
                    }
                    Button("Chat theme", systemImage: "paintpalette") {
                        if let onOpenRoomTheme { onOpenRoomTheme() } else { themeOpen = true }
                    }
                    Button("Safety number", systemImage: "shield.lefthalf.filled") { safetyOpen = true }
                    if partner.id != viewerId && detail?.isSelf != true {
                        Button("Block or report contact", systemImage: "hand.raised") {
                            contactSafetyOpen = true
                        }
                    }
                } label: {
                    ChatInk.more.medallion()
                }
                .accessibilityLabel("Chat info options")
            }
        }
        .padding(.horizontal, 14)
        .padding(.top, 2)
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier("native-chat-contact-info")
    }

    // data

    private func refreshSharedGroups(_ scope: GroupCountScope) async {
        guard let store = session.store else { return }
        let api = session.api
        func current() -> Bool {
            owns(scope.account) && countScope == scope &&
                session.ownsSignedRoomRead(api, generation: scope.account, store: store)
        }
        while current() {
            let lease = ContinuousClock().now.advanced(by: .seconds(25))
            do {
                let rows = try await session.refreshCanonicalInbox(client: api, epoch: scope.account, store: store)
                guard current() else { return }
                sharedGroups = rows.flatMap { roomInfoSharedGroupCount(inbox: $0, viewer: scope.viewer, partner: scope.peer) }
                sharedGroupLease = sharedGroups != nil ? lease : nil
            } catch {
                guard current() else { return }
                sharedGroups = nil
                sharedGroupLease = nil
            }
            do { try await Task.sleep(for: .seconds(20)) } catch { return }
        }
    }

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
        guard owns(epoch) else { return }
        guard !owner.isEmpty, prefs.viewer?.id == owner, client.userId == owner,
              PulseWalletOperations.gatewayKey(client.baseURL) == PulseWalletOperations.gatewayKey(PulseEndpoints.gatewayURL) else {
            detail = nil
            phase = .failed("The signed-in account for this chat is unavailable.")
            return
        }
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
        sharedGroups = nil; sharedGroupLease = nil
        loadTask?.cancel(); loadTask = nil
        mutationGate.cancel(); mutationTask?.cancel(); mutationTask = nil
    }

    // content

    private func content(_ detail: WireConversationSummary) -> some View {
        ScrollView {
            VStack(spacing: 12) {
                identityCard(detail)
                    .padding(.bottom, compactIdentityRhythm ? 3 : 6)
                if let roomModel {
                    RoomSharedPhotoSection(model: roomModel, session: session, prefs: prefs,
                        conversationId: conversation.id, referenceLayout: true, sharedGroups: { verifiedGroupCount })
                }
                primarySettings(detail)
                contactPanel {
                    Button { privacySettingsOpen = true } label: {
                        profileRow("Privacy and chat settings", icon: .shield)
                    }
                    Button {
                        PulseHaptics.tap()
                        if let onOpenRoomTheme { onOpenRoomTheme() } else { themeOpen = true }
                    } label: { profileRow("Chat theme", icon: .settings) }
                    Button { safetyOpen = true } label: { profileRow("Safety number", icon: .shield) }
                }
            }
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.bottom, 24)
        }
        .scrollIndicators(.hidden)
        .disabled(busy)
        .sheet(isPresented: $privacySettingsOpen) { privacySettings(detail) }
        .sheet(isPresented: $themeOpen) {
            ConvThemeSheet(conversationId: conversation.id, session: session, prefs: prefs)
        }
        .sheet(isPresented: $safetyOpen) {
            SafetySheetView(session: session, peer: partner)
        }
    }

    private func identityCard(_ detail: WireConversationSummary) -> some View {
        let person = detail.members.first(where: { $0.id == partner.id }) ?? partner
        return VStack(spacing: 4) {
            RowAvatar(name: person.name, colorName: person.color, photoPath: person.avatar ?? detail.photo,
                size: ChatMeasure.portrait, avatarShape: .circle, personID: person.id)
                .accessibilityHidden(true)
                .padding(.bottom, 4)
            Text(detail.isSelf == true ? displayName : person.name)
                .font(.title3.weight(.semibold)).multilineTextAlignment(.center)
            if partner.id == viewerId { Text("You").font(.subheadline).foregroundStyle(.secondary) }
            else if let handle = person.username, !handle.isEmpty {
                Text("@\(handle)").font(.subheadline).foregroundStyle(contactQuiet)
            }
        }
        .frame(maxWidth: .infinity)
        .padding(.top, compactIdentityRhythm ? 0 : 10)
        .padding(.bottom, compactIdentityRhythm ? 5 : 10)
        .accessibilityElement(children: .combine)
        .accessibilityIdentifier("native-chat-contact-identity")
    }

    private func contactPanel<Content: View>(@ViewBuilder content: () -> Content) -> some View {
        VStack(spacing: 0, content: content)
            .buttonStyle(.plain)
            .padding(.horizontal, 12)
            .padding(.vertical, 2)
            .background(contactMaterial, in: RoundedRectangle(cornerRadius: 16, style: .continuous))
    }

    private var photoDownloadValue: String {
        switch prefs.chatPhotoPolicy {
        case .any: return "Automatic"
        case .unmetered: return "Unmetered"
        case .manual: return "Manual"
        }
    }

    private func primarySettings(_ detail: WireConversationSummary) -> some View {
        contactPanel {
            Menu {
                if detail.isMutedNow {
                    Button("Unmute notifications", systemImage: "bell") { setMuted(nil) }
                } else {
                    mutePresetRow("Mute for 8 hours", preset: "8h")
                    mutePresetRow("Mute for 1 week", preset: "1w")
                    mutePresetRow("Mute always", preset: "always")
                }
            } label: {
                profileRow("Notifications", icon: detail.isMutedNow ? .bellOff : .bell,
                    value: detail.isMutedNow ? "Muted" : nil)
            }
            .accessibilityLabel("Notifications")
            .accessibilityValue(detail.isMutedNow ? "Muted" : "Not muted")
            Menu {
                Picker("Auto-load photos for all chats on this device", selection: Binding(
                    get: { prefs.chatPhotoPolicy },
                    set: { if owns(session.sessionGeneration) { prefs.setChatPhotoPolicy($0) } }
                )) {
                    Text("Any network").tag(ChatPhotoPolicy.any)
                    Text("Unmetered").tag(ChatPhotoPolicy.unmetered)
                    Text("Manually").tag(ChatPhotoPolicy.manual)
                }
            } label: {
                profileRow("Photo downloads", icon: .photo, value: photoDownloadValue)
            }
            .accessibilityLabel("Photo downloads")
            .accessibilityValue(photoDownloadValue)
            .accessibilityHint("Changes automatic photo downloads for all chats on this device")
            if onOpenBookmark != nil {
                Button { bookmarkOpen = true } label: { profileRow("Bookmarks", icon: .bookmark) }
                    .accessibilityLabel("Bookmarked messages")
            }
            Toggle(isOn: Binding(get: { prefs.screenPrivacy[conversation.id] ?? true }, set: { setMyScreenPrivacy($0) })) {
                profileRow("Screen privacy", icon: .lock, chevron: false)
            }
            .tint(contactAccent)
            .accessibilityLabel("Screen security for you")
            .accessibilityHint("Hides chat content when inactive, recording or mirroring. This is not a biometric chat lock.")
        }
    }

    private func privacySettings(_ detail: WireConversationSummary) -> some View {
        NavigationStack {
            List {
                Section("Screen privacy") {
                    ScreenPrivacySyncNotice(prefs: prefs, room: conversation.id)
                    if detail.isSelf != true {
                        if let reviewed = detail.screenPrivacy {
                            Toggle(isOn: Binding(get: { reviewed }, set: { setRoomScreenPrivacy($0, reviewed: reviewed) })) {
                                ChatMetadataRow(title: "Screen security for everyone", glyph: .shield, chevron: false)
                            }
                            .disabled(mutationGate.isBusy)
                            .accessibilityLabel("Screen security for everyone")
                        } else {
                            ChatMetadataRow(title: "Screen security for everyone", glyph: .shield,
                                detail: "Status unavailable", chevron: false)
                                .accessibilityElement(children: .combine)
                        }
                    }
                }
                if detail.isSelf != true {
                    Section("Disappearing messages") {
                        NativeDisappearingTimer(room: conversation.id, session: session, showsTitle: false) { reloadDetail() }
                    }
                }
                if partner.id != viewerId && detail.isSelf != true {
                    AnuxeveDmDeletionSection(session: session, room: conversation.id)
                }
            }
            .scrollContentBackground(.hidden)
            .seasonalSubpage(adaptiveInk: true)
            .navigationTitle("Chat privacy")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .cancellationAction) { Button("Done") { privacySettingsOpen = false } } }
        }
    }

    private func profileRow(_ title: String, icon: ChatInk, value: String? = nil, chevron: Bool = true) -> some View {
        // A single panel carries the actions, as in the contact reference.
        // The actual Button, Menu and Toggle own all accessibility and state.
        HStack(spacing: 10) {
            icon.glyph(17)
                .foregroundStyle(contactQuiet)
                .frame(width: 24, height: 31)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.subheadline.weight(.medium))
                    .fixedSize(horizontal: false, vertical: true)
                if let value {
                    Text(value)
                        .font(.caption)
                        .foregroundStyle(contactQuiet)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            Spacer(minLength: 4)
            if chevron { ChatInk.chevronRight.glyph(12).foregroundStyle(contactQuiet) }
        }
        .foregroundStyle(contactInk)
        .padding(.vertical, 3)
        .frame(minHeight: 50)
        .contentShape(Rectangle())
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
struct AnuxeveDmDeletionSection: View {
    @ObservedObject var session: PulseSession
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dismiss) private var returnToChat
    let room: String
    var embedded = false

    private struct Review {
        let id = UUID()
        let snapshot: AnuxeveDmDeletion
        let api: PulseAPIClient
        let epoch: UUID
        let store: PulseStore
    }

    @State private var receipt: Review?
    @State private var requested: Review?
    @State private var armed: Review?
    @State private var intent: Review?
    @State private var alertOpen = false
    @State private var readFinished = false
    @State private var reviewNotice: String?
    @State private var error: String?
    @State private var retry = 0

    @ViewBuilder
    private func controls(_ shown: Review) -> some View {
        Text("Both people permanently lose the conversation and synced drafts. Scheduled messages are cancelled and any active call in this chat ends. Exported copies and delivered notifications stay on devices.")
            .font(.caption).foregroundStyle(.secondary)
        if shown.snapshot.eligible != true {
            Text(shown.snapshot.reason ?? "Deletion unavailable").font(.caption)
        } else {
            let label = intent != nil ? "Confirming deletion…" :
                (requested != nil ? "Checking current history…" : "Review deletion")
            Button(label, role: .destructive) {
                guard owns(shown), scenePhase == .active, intent == nil, requested == nil, armed == nil,
                      receipt?.snapshot == shown.snapshot else { return }
                requested = shown; error = nil; reviewNotice = nil; retry += 1
            }.disabled(intent != nil || requested != nil || armed != nil)
        }
        if let explanation = error ?? reviewNotice {
            Text(explanation).font(.caption).foregroundStyle(.red)
        }
        if reviewNotice != nil { Button("Back to chat") { returnToChat() }.disabled(intent != nil) }
    }

    @ViewBuilder
    private var reviewContent: some View {
        if let shown = receipt, shown.snapshot.state == "active", owns(shown) {
            if embedded {
                VStack(alignment: .leading, spacing: 8) {
                    Text("Delete chat for both").font(.headline).foregroundStyle(.red)
                    controls(shown).buttonStyle(.bordered)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            } else {
                Section("Delete chat for both") { controls(shown) }
            }
        } else if let error = error ?? reviewNotice ?? (readFinished ? "Shared deletion is unavailable for this chat." : nil) {
            if embedded {
                VStack(alignment: .leading, spacing: 8) {
                    Text(error).font(.caption)
                    Button("Retry deletion status") { retry += 1 }.buttonStyle(.bordered)
                    if reviewNotice != nil { Button("Back to chat") { returnToChat() } }
                }
            } else {
                Section {
                    Text(error).font(.caption)
                    Button("Retry deletion status") { retry += 1 }
                    if reviewNotice != nil { Button("Back to chat") { returnToChat() } }
                }
            }
        } else if session.ready && session.isForeground {
            ProgressView("Checking deletion eligibility…")
        }
    }

    var body: some View {
        Group {
            reviewContent
            Color.clear.frame(height: 0).listRowInsets(EdgeInsets()).listRowBackground(Color.clear)
        }
            .alert("Permanently delete this chat?", isPresented: $alertOpen, presenting: armed) { action in
                Button("Delete for both", role: .destructive) {
                    guard intent == nil, owns(action), scenePhase == .active, armed?.id == action.id,
                          receipt?.snapshot == action.snapshot else {
                        armed = nil
                        reviewNotice = "The chat changed. Review the latest history before deleting."
                        return
                    }
                    armed = nil
                    intent = action
                }
                Button("Keep chat", role: .cancel) { armed = nil }
            } message: { _ in
                Text("This erases the chat and synced drafts for both people, cancels pending scheduled messages and ends the current call, if any. Exported copies and delivered notifications cannot be recalled.")
            }
            .onChange(of: alertOpen) { _, visible in
                if !visible && intent == nil { armed = nil }
            }
            .task(id: "\(session.sessionGeneration):\(session.api.baseURL.absoluteString):\(room):\(retry):\(intent != nil):\(session.ready):\(session.isForeground):\(scenePhase)") {
                guard scenePhase == .active, session.isForeground, session.ready else {
                    requested = nil; armed = nil; alertOpen = false
                    if intent == nil { receipt = nil; readFinished = false }
                    return
                }
                guard intent == nil, let store = session.store else { return }
                let epoch = session.sessionGeneration, api = session.api, attempt = retry
                @MainActor func current() -> Bool {
                    !Task.isCancelled && retry == attempt && scenePhase == .active && session.isForeground && session.ready && intent==nil &&
                        session.ownsSignedRoomRead(api, generation: epoch, store: store)
                }
                while current() {
                    let checking = requested
                    do {
                        // Only an explicit tap can arm a matching fresh snapshot. Passive reads never delete.
                        let next = try await api.anuxeveDmDeletion(room: room)
                        guard current(), requested?.id == checking?.id else { return }
                        requested = nil
                        if let next, next.state == "deleted" {
                            try session.acceptDmRetirement(next, epoch: epoch)
                            return
                        }
                        receipt = next.map { Review(snapshot: $0, api: api, epoch: epoch, store: store) }
                        error = nil; readFinished = true
                        if let reviewed = checking ?? armed {
                            if !owns(reviewed) || reviewed.snapshot != next || next?.state != "active" || next?.eligible != true {
                                armed = nil; alertOpen = false
                                reviewNotice = "The chat changed. Review the latest history before deleting."
                            } else if let checking {
                                armed = checking; alertOpen = true
                            }
                        }
                    } catch {
                        guard current() else { return }
                        requested = nil; receipt = nil; armed = nil; alertOpen = false; readFinished = true
                        if checking != nil { reviewNotice = "Couldn’t refresh the review. No deletion was requested." }
                        self.error = checking == nil ? "Deletion status unavailable." : nil
                    }
                    do { try await Task.sleep(for: .seconds(15)) } catch { return }
                }
            }
            .task(id: intent?.id) {
                guard let action = intent else { return }
                defer {
                    if intent?.id == action.id { intent = nil; armed = nil }
                }
                guard owns(action), scenePhase == .active,
                      receipt?.snapshot == action.snapshot else { return }
                do {
                    let result = try await action.api.anuxeveDeleteDm(action.snapshot)
                    guard owns(action) else { return }
                    try session.acceptDmRetirement(result, epoch: action.epoch)
                } catch {
                    guard owns(action) else { return }
                    receipt = nil
                    reviewNotice = (error as? PulseAPIClient.Failure)?.message ?? "Deletion not confirmed. Check again before trying."
                }
            }
            .onChange(of: session.sessionGeneration) { _, _ in
                requested = nil; receipt = nil; armed = nil; intent = nil; error = nil
                reviewNotice = nil; alertOpen = false; readFinished = false
            }
            .onChange(of:session.api.baseURL){_,_ in
                requested=nil;receipt=nil;armed=nil;intent=nil;error=nil
                reviewNotice = nil; alertOpen = false; readFinished = false
            }
    }

    private func owns(_ review: Review) -> Bool {
        !Task.isCancelled && session.ready && session.isForeground && review.snapshot.conversationId == room &&
            session.ownsSignedRoomRead(review.api, generation: review.epoch, store: review.store)
    }
}


struct RoomSharedPhotoSection: View {
    @ObservedObject var model: RoomViewModel
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    let conversationId: String
    var referenceLayout = false
    @Environment(\.dynamicTypeSize) private var typeSize
    @Environment(\.pulseBotanicalTheme) private var season
    private var soft: Bool { !season.usesSeasonalChatChrome }
    private var permitsAutomaticPreview: Bool {
        photoSettings.session != nil &&
            (photoSettings.policy == .any || (photoSettings.policy == .unmetered && photoSettings.path.eligible))
    }
    private var galleryTitle: String { referenceLayout ? "Media and photos" : "Shared photos" }
    private var tileHeight: CGFloat { referenceLayout ? 106 : 80 }
    var sharedGroups: (() -> Int?)? = nil

    @Environment(\.scenePhase) private var phase
    @Environment(\.chatPhotoEnvironment) private var photoSettings
    @State private var captureActive = UIScreen.main.isCaptured
    @State private var selected: WireChatMessage?
    @State private var photosExpanded = false
    @State private var drawnPhotoIDs: Set<String> = []

    private var guarded: Bool {
        PulseScreenSecurityPolicy.requiresProtection(room: model.freshRoomScreenPrivacy,
            personal: prefs.screenPrivacy[conversationId])
    }

    private var visible: Bool {
        phase == .active && session.isForeground && (!guarded || !captureActive)
    }

    private var hasMediaVisit: Bool {
        session.recognizesRoomMediaVisit(conversationId: conversationId, entryID: model.mediaVisitID)
    }

    private var readable: [WireChatMessage] {
        guard visible, hasMediaVisit else { return [] }
        return model.messages.filter {
            $0.conversationId == conversationId && $0.deletedAt == nil && $0.viewOnce != true &&
            !$0.hasUnrevealedMask && $0.allowsDetachedInteractionBody && !$0.id.hasPrefix("local_") &&
            PulseRemediationLogic.isAlive($0.expiresAt)
        }
    }

    var body: some View {
        Group {
            TimelineView(.periodic(from: .now, by: 1)) { _ in
                let messages = readable
                let photos = messages.reversed().filter {
                    $0.kind == "image" && $0.imagePath != nil && AnuxeveGIF.uploadPath($0.imagePath) == nil
                }
                let presentedPhotos = photosExpanded ? photos : Array(photos.prefix(4))
                let drawnCount = presentedPhotos.lazy.filter { drawnPhotoIDs.contains($0.id) }.count
                VStack(alignment: .leading, spacing: 12) {
                    if visible {
                        if typeSize.isAccessibilitySize {
                            VStack(spacing: 5) { stats(messages: messages, photos: photos) }
                        } else {
                            HStack(spacing: 5) { stats(messages: messages, photos: photos) }
                        }
                    }
                    VStack(alignment: .leading, spacing: 5) {
                        galleryHeader(photoCount: photos.count)
                        if !visible {
                            Text("Photos are hidden while the app is inactive or detects recording or mirroring.")
                                .font(.caption).foregroundStyle(.secondary)
                        } else if !hasMediaVisit {
                            Text("Shared photos aren’t available in this view.").font(.caption).foregroundStyle(.secondary)
                        } else if photos.isEmpty {
                            Text("No photos in loaded history").font(.caption).foregroundStyle(.secondary)
                        } else {
                            if !permitsAutomaticPreview {
                                Text("Photo previews aren’t set to load here. Open a photo to load it.")
                                    .font(.caption).foregroundStyle(.secondary)
                            }
                            if photosExpanded && photos.count > 4 {
                                ScrollView(.horizontal, showsIndicators: false) {
                                    LazyHStack(spacing: 4) {
                                        ForEach(Array(photos.enumerated()), id: \.element.id) { index, photo in
                                            thumbnail(photo, width: 80, position: index + 1, total: photos.count)
                                        }
                                    }
                                }
                                .frame(height: tileHeight)
                            } else {
                                let columns = Array(repeating: GridItem(.flexible(minimum: 44), spacing: 4),
                                    count: typeSize.isAccessibilitySize ? 2 : 4)
                                LazyVGrid(columns: columns, spacing: 4) {
                                    ForEach(Array(photos.prefix(4).enumerated()), id: \.element.id) { index, photo in
                                        thumbnail(photo, width: nil, position: index + 1, total: photos.count,
                                            remaining: index == 3 && photos.count > 4 ? photos.count - 4 : 0)
                                    }
                                }
                            }
                        }
                    }
                    .font(.subheadline.weight(.semibold))
                    .padding(referenceLayout ? 8 : 7)
                    .background(soft ? PulseSoftSurface.panel : Color.white.opacity(referenceLayout ? 0.083 : 0.055),
                                in: RoundedRectangle(cornerRadius: referenceLayout ? 19 : 14, style: .continuous))
                    .accessibilityElement(children: .contain)
                    .accessibilityValue(visible && hasMediaVisit && !presentedPhotos.isEmpty
                        ? "\(drawnCount) of \(presentedPhotos.count) shared photos loaded" : "")
                    .accessibilityIdentifier("native-chat-contact-media")
                }
            }
            .padding(.vertical, 2)
            .listRowBackground(Color.clear)
        }
        .background(PulseWindowPrivacyShield(policy: { guarded }))
        .fullScreenCover(item: $selected) { photo in
            if visible, let current = readable.first(where: { $0.id == photo.id && $0.imagePath == photo.imagePath }) {
                MediaLightboxView(url: nil, caption: current.content, expiresAt: current.expiresAt,
                    reviewedPhoto: current, session: session)
                    .background(PulseWindowPrivacyShield(policy: { guarded }))
            } else {
                Button("Close") { selected = nil }
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                    .background(.black)
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: UIScreen.capturedDidChangeNotification)) { _ in
            captureActive = UIScreen.main.isCaptured
            if !visible { selected = nil }
        }
        .onChange(of: visible) { _, shown in if !shown { selected = nil } }
        .onReceive(session.messageVisibilityClock) { _ in dismissUnavailablePhoto() }
        .onChange(of: model.messages) { _, _ in dismissUnavailablePhoto() }
    }

    @ViewBuilder private func galleryHeader(photoCount: Int) -> some View {
        if photoCount > 4 {
            Button {
                photosExpanded.toggle()
            } label: {
                HStack {
                    Text(galleryTitle)
                        .fixedSize(horizontal: false, vertical: true)
                    Spacer(minLength: 6)
                    (photosExpanded ? ChatInk.chevronDown : ChatInk.chevronRight)
                        .glyph(13).foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity, minHeight: ChatMeasure.action, alignment: .leading)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel(galleryTitle)
            .accessibilityValue(photosExpanded ? "Expanded" : "Collapsed")
            .accessibilityHint(photosExpanded ? "Collapses the gallery" : "Shows all loaded photos")
            .accessibilityIdentifier("native-chat-gallery-disclosure")
        } else {
            Text(galleryTitle).accessibilityAddTraits(.isHeader)
        }
    }

    private func dismissUnavailablePhoto() {
        if let selected, !readable.contains(where: { $0.id == selected.id && $0.imagePath == selected.imagePath }) {
            self.selected = nil
        }
    }

    @ViewBuilder private func stats(messages: [WireChatMessage], photos: [WireChatMessage]) -> some View {
        if referenceLayout {
            stat("Loaded messages", value: hasMediaVisit ? messages.filter { $0.kind != "system" }.count : nil,
                context: "in loaded history")
            stat("Mutual groups", value: sharedGroups?(), context: "in common in your inbox")
            stat("Spaces", value: nil, context: "Shared space membership is not available")
        } else {
            stat("Loaded photos", value: hasMediaVisit ? photos.count : nil)
            stat("Loaded links", value: hasMediaVisit ? messages.filter { $0.linkUrl != nil || $0.linkPreview != nil }.count : nil)
            stat("Loaded pins", value: hasMediaVisit ? messages.filter { $0.pinnedAt != nil }.count : nil)
        }
    }

    private func stat(_ title: String, value: Int?, context: String? = nil) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(title).font(.caption2).foregroundStyle(.secondary)
            if let value {
                Text(value.formatted()).font(.subheadline.weight(.semibold)).monospacedDigit()
            } else {
                Text("Not available").font(.caption2)
                    .foregroundStyle(.secondary)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 8)
        .padding(.vertical, 7)
        .frame(minHeight: referenceLayout ? 56 : nil, alignment: .leading)
        .background(soft ? PulseSoftSurface.panel : Color.white.opacity(0.09),
            in: RoundedRectangle(cornerRadius: referenceLayout ? 15 : 10))
        .accessibilityElement(children: .combine)
        .accessibilityHint(Text(context ?? ""))
    }

    private func thumbnail(_ photo: WireChatMessage, width: CGFloat?, position: Int, total: Int, remaining: Int = 0) -> some View {
        Button {
            if remaining > 0 { photosExpanded = true }
            else { selected = photo }
        } label: {
            GeometryReader { geometry in
                ZStack {
                    ChatInk.photo.glyph(17).foregroundStyle(.secondary)
                    if permitsAutomaticPreview {
                        let restricted = photoSettings.policy == .unmetered
                        ReviewedChatPhoto(session: session, message: photo,
                            load: ChatPhotoLoad(requireUnmetered: restricted, onFailure: {})) { image in
                            Image(uiImage: image).resizable().scaledToFill()
                                .frame(width: geometry.size.width, height: geometry.size.height)
                                .clipped()
                                .accessibilityHidden(true)
                                .onAppear { drawnPhotoIDs.insert(photo.id) }
                                .onDisappear { drawnPhotoIDs.remove(photo.id) }
                        } placeholder: { Color.clear }
                        .id(restricted ? photoSettings.path.revision : nil)
                    }
                }
                .frame(width: geometry.size.width, height: geometry.size.height)
            }
            .frame(width: width, height: tileHeight)
            .overlay {
                if remaining > 0 {
                    Rectangle().fill(.black.opacity(0.62))
                        .overlay { Text("+\(remaining)").font(.headline).foregroundStyle(.white) }
                        .accessibilityHidden(true)
                }
            }
            .background(soft ? PulseSoftSurface.control : Color.white.opacity(0.08),
                in: RoundedRectangle(cornerRadius: 10))
            .clipShape(RoundedRectangle(cornerRadius: 10))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(remaining > 0 ? "Show \(remaining) more photos" : "Open shared photo \(position) of \(total)")
        .accessibilityValue(remaining > 0 ? "" : (drawnPhotoIDs.contains(photo.id) ? "Photo loaded" : "Photo not loaded"))
        .accessibilityIdentifier("native-chat-preview-" + photo.id)
    }
}
