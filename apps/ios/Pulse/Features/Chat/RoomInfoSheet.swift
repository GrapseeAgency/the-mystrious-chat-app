import SwiftUI
import UIKit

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

    @Environment(\.pulseBotanicalTheme) private var season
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
                    HStack(spacing: 9) {
                        if season.seasonalAppearance != nil {
                            PulseSeasonImprint(theme: season, dark: true).frame(width: 24, height: 24)
                        } else {
                            Image(systemName: "clock").accessibilityHidden(true)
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
            .background { PulseChatCanvas(room: false).ignoresSafeArea() }
            .environment(\.colorScheme, .dark)
            .toolbarBackground(PulseTheme.emberChrome.opacity(0.84), for: .navigationBar)
            .toolbarBackground(.visible, for: .navigationBar)
            .toolbarColorScheme(.dark, for: .navigationBar)
            .navigationTitle("Chat info")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Back", systemImage: "chevron.left") { dismiss() }
                        .labelStyle(.iconOnly)
                }
            }
        }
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
        loadTask?.cancel(); loadTask = nil
        mutationGate.cancel(); mutationTask?.cancel(); mutationTask = nil
    }

    // content

    private func content(_ detail: WireConversationSummary) -> some View {
        List {
            Section {
                VStack(spacing: 5) {
                    RowAvatar(name: displayName, colorName: partner.color, photoPath: partner.avatar ?? detail.photo,
                        size: 64, personID: partner.id)
                    Text(displayName).font(.headline).lineLimit(2).multilineTextAlignment(.center)
                    if partner.id == viewerId {
                        Text("You").font(.caption).foregroundStyle(.secondary)
                    } else if let handle = partner.username {
                        Text("@\(handle)").font(.caption).foregroundStyle(.secondary)
                    }
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 7)
                .listRowBackground(Color.clear)
            }
            if let roomModel {
                RoomSharedPhotoSection(model: roomModel, session: session, prefs: prefs, conversationId: conversation.id)
            }

            if conversation.isSelf != true {
                Section {
                    NativeDisappearingTimer(room: conversation.id, session: session, showsTitle: false) {
                        reloadDetail()
                    }
                } header: {
                    Text("Disappearing messages")
                }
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
                    if let onOpenRoomTheme { onOpenRoomTheme() } else { themeOpen = true }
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
            if partner.id != viewerId && detail.isSelf != true {
                AnuxeveDmDeletionSection(session: session, room: conversation.id)
            }
        }
        .listStyle(.insetGrouped)
        .scrollContentBackground(.hidden)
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
                func current() -> Bool {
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

    @Environment(\.scenePhase) private var phase
    @Environment(\.chatPhotoEnvironment) private var photoSettings
    @State private var captureActive = UIScreen.main.isCaptured
    @State private var selected: WireChatMessage?
    @State private var photosExpanded = false

    private var guarded: Bool {
        PulseScreenSecurityPolicy.requiresProtection(room: model.freshRoomScreenPrivacy,
            personal: prefs.screenPrivacy[conversationId])
    }

    private var visible: Bool {
        phase == .active && session.isForeground && (!guarded || !captureActive)
    }

    private var readable: [WireChatMessage] {
        guard visible, session.recognizesRoomMediaVisit(conversationId: conversationId, entryID: model.mediaVisitID) else { return [] }
        return model.messages.filter {
            $0.conversationId == conversationId && $0.deletedAt == nil && $0.viewOnce != true &&
            !$0.hasUnrevealedMask && $0.allowsDetachedInteractionBody && !$0.id.hasPrefix("local_") &&
            PulseRemediationLogic.isAlive($0.expiresAt)
        }
    }

    var body: some View {
        Section {
            TimelineView(.periodic(from: .now, by: 1)) { _ in
                let messages = readable
                let photos = messages.reversed().filter {
                    $0.kind == "image" && $0.imagePath != nil && AnuxeveGIF.uploadPath($0.imagePath) == nil
                }
                VStack(alignment: .leading, spacing: 12) {
                    if visible {
                        HStack(spacing: 5) {
                            stat("Loaded photos", value: photos.count)
                            stat("Loaded links", value: messages.filter { $0.linkUrl != nil || $0.linkPreview != nil }.count)
                            stat("Loaded pins", value: messages.filter { $0.pinnedAt != nil }.count)
                        }
                    }
                    VStack(alignment: .leading, spacing: 3) {
                        if photos.count > 4 {
                            Button {
                                photosExpanded.toggle()
                            } label: {
                                HStack {
                                    Text("Shared photos")
                                    Spacer()
                                    Image(systemName: photosExpanded ? "chevron.down" : "chevron.right")
                                        .font(.caption.weight(.medium)).foregroundStyle(.secondary)
                                }
                                .contentShape(Rectangle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityHint(photosExpanded ? "Collapses the gallery" : "Shows all photos")
                        } else {
                            Text("Shared photos")
                        }
                        if !visible {
                            Text("Photos are hidden while this screen is captured or inactive.")
                                .font(.caption).foregroundStyle(.secondary)
                        } else if photos.isEmpty {
                            Text("No photos in loaded history").font(.caption).foregroundStyle(.secondary)
                        } else if photosExpanded && photos.count > 4 {
                            ScrollView(.horizontal, showsIndicators: false) {
                                LazyHStack(spacing: 4) {
                                    ForEach(photos) { photo in thumbnail(photo, width: 80) }
                                }
                            }
                            .frame(height: 80)
                        } else {
                            GeometryReader { proxy in
                                let width = max(1, (proxy.size.width - 9) / 4)
                                HStack(spacing: 3) {
                                    ForEach(Array(photos.prefix(4).enumerated()), id: \.element.id) { index, photo in
                                        thumbnail(photo, width: width,
                                            remaining: index == 3 && photos.count > 4 ? photos.count - index : 0)
                                    }
                                }
                            }
                            .frame(height: 80)
                        }
                    }
                    .font(.subheadline.weight(.semibold))
                    .padding(7)
                    .background(Color.white.opacity(0.055), in: RoundedRectangle(cornerRadius: 13))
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

    private func dismissUnavailablePhoto() {
        if let selected, !readable.contains(where: { $0.id == selected.id && $0.imagePath == selected.imagePath }) {
            self.selected = nil
        }
    }

    private func stat(_ title: String, value: Int) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            Text(title).font(.caption2).foregroundStyle(.secondary)
            Text(value.formatted()).font(.subheadline.weight(.semibold)).monospacedDigit()
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 8)
        .padding(.vertical, 7)
        .background(Color.white.opacity(0.09), in: RoundedRectangle(cornerRadius: 10))
        .accessibilityElement(children: .combine)
    }

    private func thumbnail(_ photo: WireChatMessage, width: CGFloat, remaining: Int = 0) -> some View {
        Button {
            if remaining > 0 { photosExpanded = true }
            else { selected = photo }
        } label: {
            let restricted = photoSettings.policy == .unmetered
            ZStack {
                Image(systemName: "photo").font(.subheadline).foregroundStyle(.secondary)
                if photoSettings.session != nil &&
                    (photoSettings.policy == .any || (restricted && photoSettings.path.eligible)) {
                    ReviewedChatPhoto(session: session, message: photo,
                        load: ChatPhotoLoad(requireUnmetered: restricted, onFailure: {})) { image in
                        Image(uiImage: image).resizable().scaledToFill()
                    } placeholder: {
                        Color.clear
                    }
                    .id(restricted ? photoSettings.path.revision : nil)
                }
            }
            .frame(width: width, height: 80)
            .overlay {
                if remaining > 0 {
                    Rectangle().fill(.black.opacity(0.62))
                        .overlay { Text("+\(remaining)").font(.headline).foregroundStyle(.white) }
                }
            }
            .background(Color.white.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
            .clipShape(RoundedRectangle(cornerRadius: 8))
        }
        .buttonStyle(.plain)
        .accessibilityLabel(remaining > 0 ? "Show \(remaining) more photos" : "Open shared photo")
    }
}
