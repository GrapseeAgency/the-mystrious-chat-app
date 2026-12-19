import SwiftUI
import UIKit

private struct ExploreProfileShellKey: EnvironmentKey {
    static let defaultValue: @MainActor () -> Bool = { false }
}

extension EnvironmentValues {
    var exploreProfileShellAllowsNavigation: @MainActor () -> Bool {
        get { self[ExploreProfileShellKey.self] }
        set { self[ExploreProfileShellKey.self] = newValue }
    }
}

/// Contacts - the native directory: every identity on this Pulse with live
/// presence rings, one-tap DM creation (server-side dedupe), and native
/// safety actions (block / report) via confirmationDialog.
struct ContactsView: View {
    @ObservedObject var session: PulseSession
    var onOpenRoom: (WireConversationSummary) -> Void

    @StateObject private var viewModel = ContactsViewModel()
    @State private var reportTarget: WireUser?
    @State private var directoryRetry = 0
    // Wave 3 - call history surface.
    @State private var callsHistoryOpen = false
    // Wave 6 - user-page push (F-CP-03) + the explicit add-contact page
    // (F-CP-02) + the safety-verified badge cache (F-CP-08).
    @State private var path = NavigationPath()
    @State private var addContactOpen = false
    @StateObject private var safetyBadges = PulseSafetyBadgeCache.shared
    // R5-A Item 2 - the A–Z index rail (web contacts-tab.tsx:141-172):
    // active letter highlight + drag-live-jump tracking.
    @State private var activeLetter: String?
    @State private var railDragging = false
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var scheme
    @Environment(\.exploreProfileShellAllowsNavigation) private var shellAllowsExplore

    @MainActor private func canPresentExploreProfile() -> Bool {
        path.isEmpty && !callsHistoryOpen && !addContactOpen && reportTarget == nil
    }

    private var contactAccent: Color {
        botanicalTheme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent
    }

    var body: some View {
        NavigationStack(path: Binding(get: { path }, set: { next in
            if next.count != path.count { session.noteRoomNavigationIntent() }
            path = next
        })) {
            list
            .background { PulseChatCanvas(.shell).ignoresSafeArea() }
            .environment(\.colorScheme, botanicalTheme.usesSeasonalChatChrome ? .dark : scheme)
            .tint(contactAccent)
            .navigationTitle("Explore")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    HStack(spacing: 2) {
                        Button {
                            session.noteRoomNavigationIntent()
                            viewModel.cancelOpening()
                            addContactOpen = true
                        } label: {
                            ChatInk.account.glyph(20)
                        }
                        .accessibilityLabel("Add contact")
                        Button {
                            session.noteRoomNavigationIntent()
                            viewModel.cancelOpening()
                            callsHistoryOpen = true
                        } label: {
                            ChatInk.call.glyph(20)
                        }
                        .accessibilityLabel("Call history")
                    }
                }
            }
            .searchable(text: $viewModel.query, placement: .navigationBarDrawer(displayMode: .automatic), prompt: "Find people")
            .refreshable { await viewModel.load(session: session) }
            .task(id: "\(session.sessionGeneration)-\(directoryRetry)-\(viewModel.query)") {
                if !viewModel.query.isEmpty {
                    do { try await Task.sleep(for: .milliseconds(280)) } catch { return }
                }
                await viewModel.load(session: session)
            }
            .navigationDestination(for: UserRoute.self) { route in
                UserPageView(
                    initial: viewModel.users.first(where: { $0.id == route.userId }),
                    userId: route.userId,
                    session: session,
                    onOpenRoom: onOpenRoom,
                )
            }
            // Wave 6 deep links - the session hands a user id over (same
            // bridge as pendingOpenRoom); consume on arrival.
            .onReceive(session.$pendingUserRoute) { route in
                guard let route else { return }
                session.consumePendingUserRoute()
                // Section 14 item 3 - a user-route requested before a NEWER
                // navigation choice yields: never displace the newer intent.
                guard route.shouldDeliver(currentGeneration: session.roomNavigationGeneration) else { return }
                session.noteRoomNavigationIntent()
                viewModel.cancelOpening()
                path.append(route)
            }
        }
        .onDisappear { viewModel.cancelOpening() }
        .onChange(of: session.sessionGeneration) { _, _ in
            viewModel.cancelOpening()
            path = NavigationPath()
        }
        .onChange(of: callsHistoryOpen) { _, open in if open { viewModel.cancelOpening() } }
        .onChange(of: addContactOpen) { _, open in if open { viewModel.cancelOpening() } }
        .onChange(of: reportTarget?.id) { _, id in if id != nil { viewModel.cancelOpening() } }
        .sheet(isPresented: $callsHistoryOpen) {
            // R2-D - web calls-page parity: tapping a row closes the history
            // and reopens the chat through the RootView linked-room bridge
            // (the same path pulse://room takes - fetch → Chats tab → open).
            CallsHistoryView(session: session, onOpenConversation: { conversationId in
                callsHistoryOpen = false
                session.pendingLinkedRoomId = conversationId
            })
        }
        .sheet(isPresented: $addContactOpen) {
            NavigationStack {
                AddContactView(session: session) { user in
                    session.noteRoomNavigationIntent()
                    addContactOpen = false
                    path.append(UserRoute(userId: user.id, name: user.name))
                } onOpenRoom: { conversation in
                    addContactOpen = false
                    onOpenRoom(conversation)
                }
            }
            .presentationDetents([.large])
            .presentationDragIndicator(.visible)
        }
        // Wave 6 - the full report panel (verbatim intro/reasons/hint) replaces
        // the Wave-0 form; the verdict toasts live in the panel itself.
        .sheet(item: $reportTarget) { target in
            ReportPanelView(reported: target, session: session) {}
        }
    }

    private var filtered: [WireUser] {
        let needle = viewModel.query.trimmingCharacters(in: .whitespaces).lowercased()
        guard !needle.isEmpty else { return viewModel.users }
        if needle.hasPrefix("@") {
            let handle = String(needle.dropFirst())
            return viewModel.users.filter { ($0.username ?? "").lowercased().hasPrefix(handle) }
        }
        return viewModel.users.filter {
            $0.name.lowercased().contains(needle) || ($0.username ?? "").lowercased().contains(needle)
        }
    }

    /// R5-A Item 2 - search REPLACES the A–Z sections with flat results
    /// (web contacts-add/search behavior; the rail hides while filtering).
    private var isFiltering: Bool {
        !viewModel.query.trimmingCharacters(in: .whitespaces).isEmpty
    }

    /// A–Z sections from the display name (case-insensitive, "#" last) -
    /// the pure grouping kernel lives in PulseAZIndex (tested).
    private var sections: [PulseAZIndex.Section<WireUser>] {
        PulseAZIndex.sections(filtered, nameOf: { $0.name })
    }

    private var list: some View {
        ScrollViewReader { proxy in
            List {
                Section{
                    AnuxeveGlobalChatPanel(session:session, canPresent: {
                        canPresentExploreProfile() && shellAllowsExplore()
                    }).id(session.sessionGeneration)
                    AnuxeveExplorePanel(session: session, canPresentProfile: canPresentExploreProfile, onProfile: { person in
                        guard canPresentExploreProfile(), shellAllowsExplore() else { return }
                        session.noteRoomNavigationIntent()
                        viewModel.cancelOpening()
                        path.append(UserRoute(userId: person.id, name: person.name))
                    }).id(session.sessionGeneration)
                }
                .listRowBackground(PulseSoftSurface.panel)
                if viewModel.loading && viewModel.users.isEmpty {
                    Section { ProgressView("Loading contacts…").tint(contactAccent) }
                } else if let error = viewModel.errorText, viewModel.users.isEmpty {
                    // Contacts, Worldwide discovery, and Global Chat have
                    // different data sources and must fail independently.
                    Section {
                        VStack {
                            ContentUnavailableCompat(title: "Contacts unavailable", systemImage: "person.2.slash", note: error)
                            Button("Retry contacts") { directoryRetry += 1 }.tint(contactAccent)
                        }
                        .modifier(PulseBotanicalPanelChrome())
                    }
                } else if isFiltering {
                    Section {
                        ForEach(filtered) { user in
                            contactRow(user)
                        }
                    } footer: {
                        listFooter
                    }
                } else {
                    ForEach(sections, id: \.letter) { section in
                        Section {
                            ForEach(section.items) { user in
                                contactRow(user)
                                    // Scroll anchor: the first row of each
                                    // section carries the rail's jump id.
                                    .id(user.id == section.items.first?.id ? "az-\(section.letter)" : user.id)
                            }
                        } header: {
                            sectionHeader(section)
                        }
                    }
                    Section {
                    } footer: {
                        listFooter
                    }
                }
            }
            .listStyle(.insetGrouped)
            .scrollContentBackground(.hidden)
            .overlay(alignment: .trailing) {
                indexRail(proxy)
            }
        }
    }

    private var listFooter: some View {
        Text("\(filtered.filter { session.onlineUserIds.contains($0.id) }.count) online · \(filtered.count) results. Tap a row to open the profile.")
            .font(.caption)
            .foregroundStyle(.secondary)
    }

    /// Sticky glass letter pill (web contacts-tab.tsx:301-309: letter +
    /// people count). The .plain list style pins it while the section
    /// scrolls, matching the web sticky header.
    private func sectionHeader(_ section: PulseAZIndex.Section<WireUser>) -> some View {
        HStack(spacing: 6) {
            Text(section.letter)
                .font(.caption.weight(.bold))
                .tracking(1)
            Text("\(section.items.count)")
                .font(.caption2.weight(.semibold))
                .foregroundStyle(.secondary)
        }
        .foregroundStyle(.secondary)
        .padding(.horizontal, 12)
        .padding(.vertical, 3)
        .background(Capsule().fill(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial)))
        .frame(maxWidth: .infinity, alignment: .leading)
        .onAppear {
            // Live active-letter tracking while scrolling (web
            // trackActiveLetter parity - the honest List-native analog).
            if !railDragging { activeLetter = section.letter }
        }
    }

    /// R5-A Item 2 - the right-edge A–Z rail (web :330-373): tap a letter →
    /// scroll to that section; DRAG along the rail → live jump letter by
    /// letter. Hidden while filtering and when there's one section or fewer
    /// (web hides at letters.length ≤ 1).
    @ViewBuilder
    private func indexRail(_ proxy: ScrollViewProxy) -> some View {
        let letters = sections.map(\.letter)
        if !isFiltering && letters.count > 1 {
            // Letters are fixed 17pt rows + 6pt top/bottom padding - the
            // drag math uses that height directly (no geometry needed).
            VStack(spacing: 0) {
                ForEach(letters, id: \.self) { letter in
                    Text(letter)
                        .font(.system(size: 9, weight: .bold, design: .rounded))
                        .monospacedDigit()
                        .foregroundStyle(activeLetter == letter ? contactAccent : PulseSoftSurface.quiet)
                        .frame(width: 20, height: 17)
                        .background {
                            // The active letter's selection (web
                            // layoutId="contacts-rail-bubble" analog).
                            if activeLetter == letter {
                                RoundedRectangle(cornerRadius: 7).fill(PulseSoftSurface.selected)
                            }
                        }
                        .contentShape(Rectangle())
                        .onTapGesture { jump(to: letter, proxy: proxy) }
                }
            }
            .padding(.vertical, 6)
            .background(PulseSoftSurface.panel, in: RoundedRectangle(cornerRadius: 11))
            // Gesture scope = the capsule strip ONLY - the full-width
            // frames below are pure layout and must stay swipe/tap
            // transparent to the rows beneath.
            .contentShape(Rectangle())
            .gesture(railDrag(letters: letters, railHeight: CGFloat(letters.count) * 17 + 12, proxy: proxy))
            .frame(maxHeight: .infinity, alignment: .center)
            .frame(maxWidth: .infinity, alignment: .trailing)
            .padding(.trailing, 2)
            .accessibilityElement(children: .contain)
            .accessibilityLabel("Contact index")
        }
    }

    private func jump(to letter: String, proxy: ScrollViewProxy) {
        PulseHaptics.tap()
        activeLetter = letter
        withAnimation(.easeOut(duration: 0.18)) {
            proxy.scrollTo("az-\(letter)", anchor: .top)
        }
    }

    /// Drag along the rail → live jump: the touch Y position maps onto the
    /// letter stack (web kinetic rail parity), with a tap haptic per new
    /// letter and the matching section scrolled into view immediately.
    private func railDrag(letters: [String], railHeight: CGFloat, proxy: ScrollViewProxy) -> some Gesture {
        DragGesture(minimumDistance: 2)
            .onChanged { value in
                guard !letters.isEmpty, railHeight > 0 else { return }
                railDragging = true
                let fraction = min(max(value.location.y / railHeight, 0), 0.999)
                let index = Int(fraction * CGFloat(letters.count))
                let letter = letters[index]
                if letter != activeLetter {
                    jump(to: letter, proxy: proxy)
                }
            }
            .onEnded { _ in
                railDragging = false
            }
    }

    private func contactRow(_ user: WireUser) -> some View {
        ContactRow(
            user: user,
            online: session.isOnline(user.id),
            isViewer: user.id == session.viewer?.id,
            safetyVerified: safetyBadges.isVerified(user.id, epoch: session.sessionGeneration),
            opening: viewModel.openingPeerId == user.id,
            actionPending: viewModel.openingPeerId != nil,
            onOpenProfile: {
                // Wave 6 - rows push the FULL user page (stats,
                // block/unblock, report, safety). Chat stays a button.
                session.noteRoomNavigationIntent()
                viewModel.cancelOpening()
                path.append(UserRoute(userId: user.id, name: user.name))
            },
            onMessage: {
                // R56 (item 12): a second tap on the row that is currently
                // opening CANCELS the pending DM resolution / call
                // preparation honestly, instead of the button being dead
                // while the spinner runs (cancelOpening retires the task;
                // the revision fences make a late completion harmless).
                if viewModel.openingPeerId == user.id {
                    viewModel.cancelOpening()
                    return
                }
                viewModel.openDM(user, session: session, onOpenRoom: onOpenRoom)
            },
        )
        // The rail strip stays usable - rows keep clear of the right edge
        // (the phone-app index-rail pattern).
        .padding(.trailing, 18)
        .swipeActions(edge: .leading, allowsFullSwipe: true) {
            Button {
                viewModel.call(user, session: session)
            } label: {
                Label("Call", systemImage: "phone.fill")
            }
            .tint(contactAccent)
            // Wave R1-W2D - real video call entry (wire kind 'video').
            Button {
                viewModel.callVideo(user, session: session)
            } label: {
                Label("Video", systemImage: "video.fill")
            }
            .tint(contactAccent)
        }
        .swipeActions(edge: .trailing, allowsFullSwipe: false) {
            Button(role: .destructive) {
                session.noteRoomNavigationIntent()
                viewModel.cancelOpening()
                Task { await viewModel.block(user, session: session) }
            } label: {
                Label("Block", systemImage: "hand.raised.fill")
            }
            Button {
                session.noteRoomNavigationIntent()
                viewModel.cancelOpening()
                reportTarget = user
            } label: {
                Label("Report", systemImage: "flag.fill")
            }
            .tint(.orange)
        }
    }
}

private struct ContactRow: View {
    let user: WireUser
    let online: Bool
    let isViewer: Bool
    /// Wave 6 - the pair's safety number is verified (F-CP-08 badge).
    var safetyVerified: Bool = false
    var opening = false
    var actionPending = false
    var onOpenProfile: () -> Void = {}
    let onMessage: () -> Void
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var contactAccent: Color {
        botanicalTheme.usesSeasonalChatChrome ? PulseTheme.emberGlowTop : PulseSoftSurface.accent
    }

    var body: some View {
        HStack(spacing: 12) {
            PulseAvatar(
                name: user.name,
                color: PulseTheme.color(named: user.color),
                photoPath: user.avatar,
                online: online,
                size: 44, subject: user.id,
            )
            VStack(alignment: .leading, spacing: 2) {
                HStack(spacing: 4) {
                    Text(user.name).font(.body.weight(.semibold))
                    // Section-5 "Encryption identity claims": the sparkle is the
                    // pair's saved safety-number COMPARISON, not a platform badge
                    // (no account-level verified flag exists on the wire) and not
                    // a proof of end-to-end encryption.
                    if safetyVerified {
                        Image(systemName: "checkmark.seal.fill")
                            .font(.caption)
                            .foregroundStyle(PulseTheme.emberOnline)
                            .accessibilityLabel("Comparison verified")
                    }
                    if isViewer {
                        Text("You")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(PulseTheme.emberOnline)
                            .padding(.horizontal, 6)
                            .padding(.vertical, 2)
                            .background(Capsule().fill(PulseTheme.emberOnline.opacity(0.14)))
                    }
                }
                Text(subtitle)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .contentShape(Rectangle())
            .onTapGesture {
                PulseHaptics.tap()
                onOpenProfile()
            }
            Button {
                onMessage()
            } label: {
                if opening {
                    ProgressView().controlSize(.small).tint(contactAccent)
                } else {
                    Label {
                        Text("Chat").font(.footnote.weight(.semibold))
                    } icon: {
                        ChatInk.message.glyph(15)
                    }
                }
            }
            .tint(contactAccent)
            .buttonStyle(.bordered)
            .disabled(isViewer || actionPending)
        }
        .padding(.vertical, 2)
        .accessibilityElement(children: .contain)
        .accessibilityLabel("\(user.name), double-tap Chat to message, or open the profile from the row")
    }

    /// F-CP-09 - status rows: the stored statusEmoji is an icon ID; the row
    /// speaks its human label (web status-glyph LABEL_BY_ID), never a raw emoji.
    private var subtitle: String {
        if let emoji = user.statusEmoji, !emoji.isEmpty {
            let id = PulseStatusIconId.normalize(emoji) ?? PulseStatusIconId.fallback
            if let text = user.statusText, !text.isEmpty {
                return "\(id.label) \u{00B7} \(text)"
            }
            return id.label
        }
        if let text = user.statusText, !text.isEmpty { return text }
        return user.username.map { "@\($0)" } ?? "On Pulse"
    }
}

/// Contacts state holder (UDF).
@MainActor
final class ContactsViewModel: ObservableObject {
    @Published private(set) var users: [WireUser] = []
    @Published private(set) var loading = false
    @Published private(set) var errorText: String?
    @Published var query = ""

    @Published private(set) var openingPeerId: String?
    private var directoryRevision: UInt = 0
    private var directoryOwner: UUID?
    private var loadedDirectoryQuery: String?
    private var openingRevision: UInt = 0
    private var openingTask: Task<Void, Never>?

    func load(session: PulseSession) async {
        let api = session.api, epoch = session.sessionGeneration, store = session.store
        if directoryOwner != epoch {
            directoryOwner = epoch
            users = []
            errorText = nil
            query = ""
        }
        guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
        let requested = String(query.trimmingCharacters(in: .whitespacesAndNewlines).prefix(64))
        if loadedDirectoryQuery != requested { users = []; errorText = nil }
        directoryRevision &+= 1
        let revision = directoryRevision
        loading = users.isEmpty
        defer { if directoryRevision == revision { loading = false } }
        do {
            let fresh = try await api.users(query: requested)
            guard !Task.isCancelled, directoryRevision == revision, session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  String(query.trimmingCharacters(in: .whitespacesAndNewlines).prefix(64)) == requested else { return }
            users = fresh
            loadedDirectoryQuery = requested
            errorText = nil
        } catch {
            guard !Task.isCancelled, directoryRevision == revision, session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            if users.isEmpty { errorText = ChatsViewModel.describe(error) }
            else { session.toasts.show(ChatsViewModel.describe(error)) }
        }
    }

    func cancelOpening() {
        openingRevision &+= 1
        openingTask?.cancel()
        openingTask = nil
        openingPeerId = nil
    }

    func openDM(_ user: WireUser, session: PulseSession, onOpenRoom: @escaping (WireConversationSummary) -> Void) {
        open(user, session: session, kind: nil, onOpenRoom: onOpenRoom)
    }

    func call(_ user: WireUser, session: PulseSession) {
        open(user, session: session, kind: .voice, onOpenRoom: { _ in })
    }

    func callVideo(_ user: WireUser, session: PulseSession) {
        open(user, session: session, kind: .video, onOpenRoom: { _ in })
    }

    private func open(_ user: WireUser, session: PulseSession, kind: CallKind?,
                      onOpenRoom: @escaping (WireConversationSummary) -> Void) {
        guard openingPeerId == nil, let viewer = session.viewer, user.id != viewer.id else { return }
        let api = session.api, epoch = session.sessionGeneration, engine = session.callEngine
        if kind != nil && engine == nil {
            session.toasts.show("Calls aren't ready yet - try again in a moment.")
            return
        }
        openingRevision &+= 1
        session.noteRoomNavigationIntent()
        let revision = openingRevision, navigation = session.roomNavigationGeneration
        openingPeerId = user.id
        PulseHaptics.tap()
        openingTask = Task { @MainActor [weak self] in
            guard let self else { return }
            defer {
                if openingRevision == revision { openingPeerId = nil; openingTask = nil }
            }
            do {
                let conversation = try await PulseConversationNavigation.create(viewerId: viewer.id,
                    memberIds: [user.id], isGroup: false) {
                    try await api.createConversation(memberIds: [user.id], isGroup: false)
                }
                guard !Task.isCancelled, openingRevision == revision, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                session.noteInboxChanged()
                if let kind {
                    let peer = CallPeer(id: user.id, name: user.name, color: user.color, avatar: user.avatar)
                    engine?.startOutgoing(to: peer, conversationId: conversation.id, kind: kind)
                } else {
                    PulseHaptics.success()
                    onOpenRoom(conversation)
                }
            } catch {
                guard !Task.isCancelled, openingRevision == revision, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                PulseHaptics.warning()
                session.toasts.show(ChatsViewModel.describe(error))
            }
        }
    }

    func block(_ user: WireUser, session: PulseSession) async {
        let api = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
        let gateway = PulseWalletOperations.gatewayKey(api.baseURL)
        let journal = PulseSection8Journal.shared
        guard let intent = journal.enqueueOrReusePairBlock(owner: api.userId, gateway: gateway, target: user.id) else {
            session.toasts.show("Couldn’t save your block request.")
            return
        }
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        let stamp = formatter.string(from: Date(timeIntervalSince1970: Double(intent.intentAtMs) / 1000))
        do {
            try await api.block(userId: user.id, clientId: intent.clientId, intentAt: stamp)
            guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            journal.confirm(owner: api.userId, clientId: intent.clientId)
            PulseHaptics.success()
            // Wave 6 - verbatim pair-toast (UserPage parity).
            session.toasts.show("Blocked \(user.name)")
        } catch {
            guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            if (error as? PulseAPIClient.Failure)?.code == "stale_block_intent" {
                journal.confirm(owner: api.userId, clientId: intent.clientId)
            }
            session.toasts.show(ChatsViewModel.describe(error))
        }
    }
}


@MainActor
struct AnuxeveExplorePanel: View {
    @ObservedObject var session:PulseSession
    let canPresentProfile: @MainActor () -> Bool
    let onProfile:(AnuxeveDiscoveryPerson)->Void
    @Environment(\.exploreProfileShellAllowsNavigation) private var shellAllowsProfile
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast
    private var soft: Bool { theme == .glass }
    private var exploreInk: Color { soft ? PulseSoftSurface.ink : .primary }
    private var exploreQuiet: Color { soft ? PulseSoftSurface.quiet : .secondary }
    private struct ExploreQuery:Hashable{
        let epoch:UUID
        let scope:String, text:String, after:String
        let revision:Int, retry:Int
        let region:String?
        let proofRevision:Int?
        var trailKey: Self {
            Self(epoch: epoch, scope: scope, text: text, after: "", revision: revision, retry: 0,
                 region: region, proofRevision: proofRevision)
        }
    }
    @State private var trail: ExplorePageTrail<ExploreQuery>?
    @State private var directoryFence = UUID()
    private struct ExploreTap: Hashable {
        let query: ExploreQuery
        let peer: String
        let spotlight: Bool
        let navigation: UUID
        let token = UUID()
    }
    private enum ExploreNoticeKind: String {
        case unconfirmed = "Couldn’t confirm this profile. Try again."
        case removed = "This profile is no longer in these results."
    }
    private struct ExploreNotice {
        let tap: ExploreTap
        let kind: ExploreNoticeKind
    }
    @State private var profileTap: ExploreTap?
    @State private var profileError: ExploreNotice?
    @State private var pageIdentity:ExploreQuery?
    @State private var confirmed:AnuxeveDiscoveryPreference?
    @State private var draft:AnuxeveDiscoveryPreference?
    @State private var opened=false
    @State private var error:String?
    @State private var saveError:String?
    private let privacySaveUnconfirmed = "Save wasn’t confirmed. Check your last confirmed settings before trying again."
    @State private var unsupported=false
    private struct ExploreScope: Equatable {
        let epoch: UUID
        let owner: String
        let gateway: URL
        let credential: String
    }
    @State private var reviewedScope: ExploreScope?
    @State private var scopeGeneration = UUID()
    @State private var settingsRead=UUID()
    private var exploreScope: ExploreScope? {
        let api = session.api
        guard session.viewer?.id == api.userId, let token = api.authToken, !token.isEmpty else { return nil }
        return ExploreScope(epoch: session.sessionGeneration, owner: api.userId, gateway: api.baseURL, credential: token)
    }
    private var currentSettings: Bool { reviewedScope != nil && reviewedScope == exploreScope }
    @State private var pageError:String?
    @State private var page:AnuxeveDiscoveryPage?
    @State private var directoryRetirementTick = ContinuousClock().now
    @State private var input=""
    @State private var query=""
    @State private var regionInput=""
    @State private var regionQuery:String?
    @State private var supportsRegionFilter=false
    @State private var supportsSaveProof=false
    @State private var requiresProof=false
    @State private var after=""
    @State private var retry=0
    @State private var browseRetry=0
    @State private var saveIntent:AnuxeveDiscoveryPreference?
    private enum SearchField: Hashable { case person, region }
    @FocusState private var searchFocus: SearchField?
    private var allowsRegionQuery: Bool { confirmed?.visibility == "global" && supportsRegionFilter }
    private var needle: String { input.trimmingCharacters(in: .whitespacesAndNewlines) }
    private var draftedRegion: String? {
        let region = regionInput.trimmingCharacters(in: .whitespacesAndNewlines)
        return allowsRegionQuery && !region.isEmpty ? region : nil
    }
    private var searchMatches: Bool {
        guard needle.utf8.elementsEqual(query.utf8) else { return false }
        switch (draftedRegion, allowsRegionQuery ? regionQuery : nil) {
        case (nil, nil): return true
        case let (draft?, applied?): return draft.utf8.elementsEqual(applied.utf8)
        default: return false
        }
    }
    private var privacyPending: Bool { draft != nil && draft != confirmed }
    private var showingProfileReview: Bool {
        opened && currentSettings && scenePhase == .active && session.isForeground &&
            shellAllowsProfile() && canPresentProfile()
    }
    private func retireProfileReview() {
        guard profileTap != nil else { return }
        directoryFence = UUID()
        profileTap = nil
    }
    private var canEditSearch: Bool {
        !privacyPending && opened && currentSettings && scenePhase == .active && saveIntent == nil &&
            (confirmed?.visibility == "global" || confirmed?.visibility == "region")
    }
    private func invalidateSelection() {
        page = nil; pageIdentity = nil; pageError = nil
        profileTap = nil; profileError = nil
    }
    private func submitSearch() {
        guard canEditSearch, !searchMatches, exploreSearchIssue(needle) == nil else { return }
        let submitted = needle, broad = draftedRegion
        retireDirectory()
        input = submitted; query = submitted; regionInput = broad ?? ""; regionQuery = broad
        searchFocus = nil
    }
    private func clearSearch() {
        guard canEditSearch else { return }
        retireDirectory(); input = ""; query = ""; regionInput = ""; regionQuery = nil
        searchFocus = nil
    }
    private var browseKey:ExploreQuery?{
        guard !privacyPending,searchMatches,opened,scenePhase == .active,currentSettings,saveIntent==nil,let pref=confirmed,pref.visibility != "off" else{return nil}
        return ExploreQuery(epoch:session.sessionGeneration,scope:pref.visibility,text:query,after:after,
            revision:pref.revision,retry:browseRetry,region:pref.visibility=="global" && supportsRegionFilter ? regionQuery : nil,
            proofRevision:requiresProof ? pref.revision : nil)
    }
    var body:some View {
        let request=browseKey
        let reviewedPage = request != nil && pageIdentity == request ? page : nil
        let displayNow = max(directoryRetirementTick, ContinuousClock().now)
        let visiblePage = reviewedPage.flatMap { $0.isDisplayable(at: displayNow) ? $0 : nil }
        let deadlines = (reviewedPage.map { Array($0.spotlightDeadlines.values) } ?? []) +
            (reviewedPage?.pageDeadline.map { [$0] } ?? []) + (trail?.deadlines ?? [])
        let controls=textSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment:.leading,spacing:8))
            : AnyLayout(HStackLayout(spacing:8))
        VStack(alignment:.leading,spacing:12){
            if session.viewer != nil{
                Button {
                    if opened { resetExplore(); opened = false }
                    else if exploreScope != nil { opened = true }
                } label: {
                    HStack(spacing: 11) {
                        ChatInk.explore.glyph(20)
                            .foregroundStyle(soft ? PulseSoftSurface.accent : .accentColor)
                            .frame(width: 36, height: 36)
                            .background(soft ? PulseSoftSurface.control : Color.secondary.opacity(0.10),
                                        in: RoundedRectangle(cornerRadius: 11))
                        VStack(alignment: .leading, spacing: 3) {
                            Text("Discover people")
                                .font(.subheadline.weight(.semibold)).foregroundStyle(exploreInk)
                            Text(opened ? "Discovery settings and results" : "Find people by name or username")
                                .font(.footnote).foregroundStyle(exploreQuiet)
                        }
                        .fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 4)
                        (opened ? ChatInk.close : ChatInk.chevronRight).glyph(14).foregroundStyle(exploreQuiet)
                    }
                    .padding(10)
                    .frame(maxWidth: .infinity, minHeight: 54, alignment: .leading)
                    .background(soft ? PulseSoftSurface.panel : Color.secondary.opacity(0.06),
                                in: RoundedRectangle(cornerRadius: 16))
                    .overlay {
                        if raised || contrast == .increased {
                            RoundedRectangle(cornerRadius: 16)
                                .strokeBorder(soft ? PulseSoftSurface.strongStroke : Color.primary.opacity(0.7))
                                .allowsHitTesting(false)
                        }
                    }
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .disabled(exploreScope == nil)
                .accessibilityLabel(opened ? "Close Explore" : "Explore · discover people")
                .accessibilityValue(opened ? "Expanded" : "Collapsed")
                if opened{
                    if currentSettings, let saveError { Text(saveError).font(.caption).foregroundStyle(.secondary) }
                    if currentSettings,let error{Text(error).font(.caption);Button("Retry settings"){retry+=1}}
                    if currentSettings,unsupported{Text("Explore is not available on this server.").font(.caption)}
                    if !currentSettings || (confirmed==nil&&error==nil && !unsupported){ProgressView("Loading discovery settings…")}
                    if currentSettings,let pref=draft ?? confirmed{
                        if let saved = confirmed { Text(confirmedPrivacyLabel(saved)).font(.subheadline.weight(.semibold)) }
                        Text("Choose who can discover you in the saved directory. These settings don’t use your device location.").font(.caption).foregroundStyle(.secondary)
                        let visibility=Binding(get:{pref.visibility},set:{v in
                            var next=pref;next.visibility=v;next.region=v=="region" ? pref.region ?? "":nil
                            if v != "global" { next.worldwideRegion=nil }
                            retireDirectory();draft=next
                        })
                        if textSize.isAccessibilitySize{
                            Picker("Discovery visibility",selection:visibility){visibilityOptions}
                                .pickerStyle(.menu).disabled(saveIntent != nil)
                        }else{
                            Picker("Discovery visibility",selection:visibility){visibilityOptions}
                                .pickerStyle(.segmented).disabled(saveIntent != nil)
                        }
                        if pref.visibility=="region"{
                            TextField("Province or state",text:Binding(get:{pref.region ?? ""},set:{v in var next=pref;next.region=String(v.prefix(64));retireDirectory();draft=next})).textFieldStyle(.roundedBorder).disabled(saveIntent != nil)
                        }
                        if pref.visibility == "region" {
                            Text("Chosen-region Nearby matches people who chose the same province or state, without using device location or showing distance.")
                                .font(.caption).foregroundStyle(.secondary)
                        }
                        if pref.visibility=="global" && supportsRegionFilter {
                            TextField("Share a broad region (optional)",text:Binding(get:{pref.worldwideRegion ?? ""},set:{v in
                                var next=pref;next.worldwideRegion=String(v.prefix(64));retireDirectory();draft=next
                            })).textFieldStyle(.roundedBorder).disabled(saveIntent != nil)
                            Text("Only add a province or state if you want to appear in searches for it. Leave it blank to keep your region private.")
                                .font(.caption).foregroundStyle(.secondary)
                        }
                        if draft != nil,let saved=confirmed{
                            let reviewNeeded=pref.revision != saved.revision
                            let regionValid=pref.visibility != "region" || !(pref.region ?? "").trimmingCharacters(in:.whitespacesAndNewlines).isEmpty
                            let worldwideValid=supportsRegionFilter || (pref.worldwideRegion ?? "").trimmingCharacters(in:.whitespacesAndNewlines).isEmpty
                            if reviewNeeded{
                                Text("Your draft is based on older settings. Compare it with the last confirmed settings before saving again.").font(.caption)
                                Button("Review my draft against the latest settings"){
                                    retireDirectory();draft=AnuxeveDiscoveryPreference(visibility:pref.visibility,region:pref.region,
                                        revision:saved.revision,worldwideRegion:pref.worldwideRegion)
                                }.disabled(saveIntent != nil)
                            }
                            if !regionValid{Text("Enter a province or state to use Region.").font(.caption)}
                            if !worldwideValid{
                                Text("Remove the optional region to use this server.").font(.caption)
                                Button("Remove region from draft"){var next=pref;next.worldwideRegion=nil;retireDirectory();draft=next}
                                    .disabled(saveIntent != nil)
                            }
                            controls{
                                Button("Save privacy"){if currentSettings && scenePhase == .active { saveIntent=pref }}.buttonStyle(.borderedProminent)
                                    .disabled(reviewNeeded || !regionValid || !worldwideValid || pref==saved || scenePhase != .active)
                                Button("Discard"){draft=nil;saveError=nil}.buttonStyle(.borderless)
                            }.disabled(saveIntent != nil)
                        }
                        if privacyPending { Text("Save or discard the privacy change before browsing.").font(.caption) }
                        if let saved = confirmed, saved.visibility != "off" {
                            if confirmed?.visibility == "region" {
                                ApproximateNearbyPanel(session:session,api:session.api,epoch:session.sessionGeneration,
                                    revision:Int64(saved.revision),holdsRegion:{
                                        showingProfileReview && !privacyPending && saveIntent == nil &&
                                        confirmed?.visibility == "region" && confirmed?.revision == saved.revision
                                    },onProfile:{ person in
                                        guard showingProfileReview,!privacyPending,saveIntent == nil,
                                              confirmed?.visibility == "region",confirmed?.revision == saved.revision else { return }
                                        onProfile(person)
                                    })
                                    .id("\(scopeGeneration):nearby-live:\(saved.revision)")
                                Text("People in your chosen region").font(.subheadline.weight(.semibold))
                                    .accessibilityAddTraits(.isHeader)
                            }
                            if confirmed?.visibility=="global" {
                                DiscoveryBoostControl(session:session, gatewayAPI:session.api,
                                    ownerEpoch:session.sessionGeneration, savedRevision:saved.revision, canPresent:{
                                        showingProfileReview && !privacyPending && saveIntent == nil &&
                                        confirmed?.visibility == "global" && confirmed?.revision == saved.revision
                                    }, onChanged:{
                                        if currentSettings { after="";browseRetry+=1 }
                                    })
                                    .id("\(scopeGeneration):boost:\(saved.revision)")
                            }
                            let fieldIssue = exploreSearchIssue(needle)
                            TextField("Name or @username", text: Binding(get: { input }, set: { value in
                                input = value
                                if !searchMatches { retireDirectory() }
                            }))
                                .textInputAutocapitalization(.never).autocorrectionDisabled()
                                .textFieldStyle(.roundedBorder).focused($searchFocus, equals: .person)
                                .submitLabel(.search).onSubmit { submitSearch() }
                            if allowsRegionQuery {
                                TextField("Search in a province or state", text: Binding(get: { regionInput }, set: { value in
                                    regionInput = String(value.prefix(64))
                                    if !searchMatches { retireDirectory() }
                                }))
                                    .textFieldStyle(.roundedBorder).focused($searchFocus, equals: .region)
                                    .submitLabel(.search).onSubmit { submitSearch() }
                            }
                            Text(fieldIssue ?? (searchMatches ? "Enter the full @username for an exact match." : "Press Search to see matches."))
                                .font(.caption).foregroundStyle(.secondary)
                            controls {
                                searchAction("Search", action: submitSearch).disabled(searchMatches || fieldIssue != nil || !canEditSearch)
                                if !input.isEmpty || !query.isEmpty || draftedRegion != nil || regionQuery != nil {
                                    searchAction("Clear search", action: clearSearch).disabled(!canEditSearch)
                                }
                            }.buttonStyle(.borderless)
                            if allowsRegionQuery && regionQuery != nil {
                                searchAction("Clear region filter") {
                                    retireDirectory(); regionInput = ""; regionQuery = nil
                                }.buttonStyle(.borderless).disabled(saveIntent != nil)
                            }
                            if let profileTap, profileTap.query == browseKey { ProgressView("Confirming profile…") }
                            if let profileError, profileError.tap.query == browseKey {
                                Text(profileError.kind.rawValue).font(.caption)
                            }
                            if browseKey != nil,pageIdentity==browseKey,let pageError{
                                Text(pageError).font(.caption)
                                controls{
                                    Button("Retry people"){browseRetry+=1}
                                    Button("Refresh discovery settings"){after="";retry+=1;browseRetry+=1}
                                }
                            }
                            else if let page = visiblePage {
                                let featured = people(onSpotlight: true, in: page, at: displayNow)
                                if !featured.isEmpty {
                                    Text("Worldwide spotlights").font(.subheadline.weight(.semibold))
                                        .foregroundStyle(exploreInk)
                                        .accessibilityAddTraits(.isHeader)
                                    ForEach(featured) { person in
                                        exploreResult(person, request: request, spotlight: true)
                                    }
                                }
                                if page.proof?.relevanceRanks?.contains(where: { $0 == 1 || $0 == 2 }) == true {
                                    Text("Exact matches come first. Membership can change the order of partial matches.")
                                        .font(.caption).foregroundStyle(.secondary)
                                }
                                if page.people.isEmpty && featured.isEmpty{
                                    Text(!after.isEmpty ? "No more people on this page." :
                                        (!query.isEmpty || regionQuery != nil ? "No people match these filters." : "No people are available in this view yet.")).font(.caption)
                                }
                                ForEach(people(onSpotlight: false, in: page, at: displayNow)) { person in
                                    exploreResult(person, request: request, spotlight: false)
                                }
                            }else if browseKey != nil {
                                ProgressView(reviewedPage == nil ? "Finding people…" : "Refreshing people…")
                                if reviewedPage != nil { Button("Retry people") { browseRetry+=1 } }
                            }
                            if let request, !request.after.isEmpty || visiblePage?.nextCursor != nil {
                                let actions = pageActions(request, visiblePage, displayNow)
                                ViewThatFits(in: .horizontal) {
                                    HStack(spacing: 10) { actions }.fixedSize(horizontal: true, vertical: false)
                                    VStack(alignment: .leading, spacing: 4) { actions }
                                }.buttonStyle(.borderless)
                            }
                        }
                    }
                }
            }
        }
        .task(id:"\(scopeGeneration):\(opened):\(retry):\(saveIntent != nil):\(scenePhase)"){
            guard opened,scenePhase == .active,saveIntent==nil else{return}
            while !Task.isCancelled,opened,scenePhase == .active,saveIntent==nil {
                await load()
                if unsupported{return}
                do{try await Task.sleep(for:.seconds(15))}catch{return}
            }
        }
        .task(id:request){await browse(request)}
        .task(id: profileTap) { await confirmProfileTap(profileTap) }
        .onChange(of: showingProfileReview) { _, showing in
            if !showing { retireProfileReview() }
        }
        .onChange(of: session.roomNavigationGeneration) { _, navigation in
            if let profileTap, profileTap.navigation != navigation { retireProfileReview() }
        }
        .onDisappear { retireProfileReview() }
        .task(id: deadlines) {
            let clock = ContinuousClock()
            for deadline in deadlines.sorted() {
                do { try await clock.sleep(until: deadline, tolerance: .zero) } catch { return }
                guard !Task.isCancelled else { return }
                let now = clock.now
                directoryRetirementTick = now
                trail = trail?.pruned(now)
            }
        }
        .onChange(of: after) { _, cursor in if cursor.isEmpty { trail = nil } }
        .onChange(of: request) { _, latest in
            if let profileTap, profileTap.query != latest { self.profileTap = nil }
        }
        .task(id:saveIntent){await save()}
        .onChange(of:scenePhase){_,phase in
            if phase != .active {
                if saveIntent != nil { saveError = privacySaveUnconfirmed }
                settingsRead=UUID();confirmed=nil;supportsRegionFilter=false;supportsSaveProof=false
                saveIntent=nil;retireDirectory()
            }
        }
        .onChange(of: exploreScope) { _, _ in
            scopeGeneration = UUID()
            resetExplore()
            opened = false
        }
    }
    private func exploreResult(_ person: AnuxeveDiscoveryPerson, request: ExploreQuery?, spotlight: Bool) -> some View {
        let checking = profileTap.map {
            $0.query == request && $0.peer == person.id && $0.spotlight == spotlight
        } ?? false
        return Button {
            if let request { reviewProfile(person.id, in: request, spotlight: spotlight) }
        } label: {
            HStack(spacing: 11) {
                PulseAvatar(name: person.name, color: PulseTheme.color(named: person.color), photoPath: person.avatar,
                    size: 40, subject: person.id)
                    .accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 3) {
                    Text(person.name).font(.body.weight(.medium)).foregroundStyle(exploreInk)
                    if let username = person.username, !username.isEmpty {
                        Text("@" + username).font(.footnote).foregroundStyle(exploreQuiet)
                    }
                }
                .fixedSize(horizontal: false, vertical: true)
                Spacer(minLength: 4)
                if checking { ExploreProfileIndexMark(checking: true).accessibilityLabel("Confirming profile") }
                else { ChatInk.chevronRight.glyph(14).foregroundStyle(exploreQuiet) }
            }
            .padding(.horizontal, 7)
            .padding(.vertical, 5)
            .frame(maxWidth: .infinity, minHeight: 52, alignment: .leading)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .disabled(profileTap != nil)
    }

    @ViewBuilder private func pageActions(_ q: ExploreQuery, _ shown: AnuxeveDiscoveryPage?,
                                          _ now: ContinuousClock.Instant) -> some View {
        if !q.after.isEmpty {
            searchAction("First page") { if browseKey == q { retireDirectory() } }
        }
        if trail?.previous(key: q.trailKey, current: q.after, at: now) != nil {
            searchAction("Previous page") {
                guard browseKey == q,
                      let prior = trail?.previous(key: q.trailKey, current: q.after, at: ContinuousClock().now) else { return }
                invalidateSelection()
                trail = prior.cursor.isEmpty ? nil : prior; after = prior.cursor; browseRetry += 1
            }
        }
        if let next = shown?.nextCursor {
            searchAction("Next page") {
                let pressed = ContinuousClock().now
                guard browseKey == q, pageIdentity == q, let latest = page, latest.nextCursor == next,
                      latest.isDisplayable(at: pressed) else { return }
                trail = q.proofRevision != nil && latest.proof?.cursorVersion == 2 ?
                    ExplorePageTrail.advance(trail, key: q.trailKey, current: q.after, next: next, at: pressed) : nil
                invalidateSelection(); after = next; browseRetry += 1
            }
        }
    }

    private func searchAction(_ title: LocalizedStringKey, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title).frame(minWidth: 44, minHeight: 44).contentShape(Rectangle())
        }
    }
    // A signed read describes current saved settings; it isn't proof of a specific attempted write.
    private func confirmedPrivacyLabel(_ saved: AnuxeveDiscoveryPreference) -> String {
        switch saved.visibility {
        case "region":
            return "Last confirmed: Nearby · " + (saved.region ?? "")
        case "global":
            guard supportsRegionFilter else { return "Last confirmed: Worldwide" }
            return "Last confirmed: Worldwide" + (saved.worldwideRegion.map { " · shared region: " + $0 } ?? " · no region shared")
        default:
            return "Last confirmed: Hidden"
        }
    }

    @ViewBuilder private var visibilityOptions:some View{
        Text("Hidden").tag("off");Text("Nearby").tag("region");Text("Worldwide").tag("global")
    }
    private func current(_ gen: UUID, _ client: PulseAPIClient) -> Bool {
        !Task.isCancelled && gen == session.sessionGeneration && client.userId == session.viewer?.id &&
            client.baseURL == session.api.baseURL && client.authToken?.isEmpty == false && client.authToken == session.api.authToken
    }
    private func resetExplore() {
        settingsRead=UUID(); directoryFence=UUID(); trail=nil
        reviewedScope=nil;confirmed=nil;draft=nil;page=nil;pageIdentity=nil;pageError=nil
        error=nil;saveError=nil;unsupported=false;saveIntent=nil;supportsRegionFilter=false;supportsSaveProof=false
        profileTap=nil;profileError=nil
        query="";input="";after="";regionInput="";regionQuery=nil;requiresProof=false
    }
    private func retireDirectory(){
        directoryFence=UUID()
        browseRetry+=1;trail=nil;page=nil;pageIdentity=nil;pageError=nil;profileTap=nil;profileError=nil;after=""
    }
    private func load() async{
        let gen=session.sessionGeneration,client=session.api
        guard current(gen,client),opened,scenePhase == .active,let scope=exploreScope else{return}
        if !currentSettings{resetExplore()}
        let ticket=UUID()
        settingsRead=ticket
        do{
            let r=try await client.anuxeveDiscoverySettings()
            guard current(gen,client),settingsRead==ticket,opened,scenePhase == .active else{return}
            let next=r?.preference
            let regionSupport = r?.canShareWorldwideRegion == true
            let proofRequired = requiresProof || r?.resultProofVersion == 1
            if confirmed != next || supportsRegionFilter != regionSupport || requiresProof != proofRequired {
                retireDirectory()
                if next?.visibility != "global" || !regionSupport { regionInput="";regionQuery=nil }
            }
            confirmed=next;supportsRegionFilter=regionSupport;supportsSaveProof=r?.saveOperationVersion==1
            error=nil;unsupported=r==nil;reviewedScope=scope
            requiresProof=proofRequired
        }catch{
            if current(gen,client),settingsRead==ticket,opened,scenePhase == .active{
                confirmed=nil;supportsRegionFilter=false;supportsSaveProof=false;retireDirectory()
                unsupported=false;self.error="Couldn’t load discovery settings."
                reviewedScope=scope
            }
        }
    }
    // Keep the two displayed directories disjoint using Spotlight's current lease.
    private func people(onSpotlight spotlight: Bool, in page: AnuxeveDiscoveryPage,
                        at now: ContinuousClock.Instant) -> [AnuxeveDiscoveryPerson] {
        let featured = page.currentSpotlights(at: now)
        if spotlight { return featured }
        if featured.isEmpty { return page.people }
        let featuredIDs = Set(featured.map(\.id))
        return page.people.filter { !featuredIDs.contains($0.id) }
    }
    private func retireRestoredNotice(in query: ExploreQuery, latest: AnuxeveDiscoveryPage) {
        let now = ContinuousClock().now
        guard let notice = profileError, notice.kind == .removed,
              notice.tap.query == query, latest.isDisplayable(at: now) else { return }
        if people(onSpotlight: notice.tap.spotlight, in: latest, at: now).contains(where: { $0.id == notice.tap.peer }) {
            profileError = nil
        }
    }
    private func browse(_ request:ExploreQuery?) async{
        guard !Task.isCancelled,browseKey==request else{return}
        page=nil;pageError=nil;pageIdentity=nil
        guard let request else{return}
        let client=session.api
        while current(request.epoch,client) && browseKey==request{
            // Let the deliberate profile check own this turn. Keep the normal poll cadence;
            // an old response may not overwrite what the newer checked snapshot observed.
            if profileTap != nil {
                do { try await Task.sleep(for: .seconds(15)) } catch { return }
                continue
            }
            let fence = directoryFence
            var nextReadSeconds = 15
            do{
                let result=try await client.anuxeveDiscover(scope:request.scope,query:request.text,after:request.after,inRegion:request.region,proofRevision:request.proofRevision)
                guard current(request.epoch,client),browseKey==request else{return}
                if directoryFence==fence {
                    page=result;pageError=nil;pageIdentity=request
                    retireRestoredNotice(in: request, latest: result)
                }
            }catch{
                guard current(request.epoch,client),browseKey==request else{return}
                let failure = error as? PulseAPIClient.Failure
                nextReadSeconds = max(nextReadSeconds, failure?.retryAfter ?? 0)
                if directoryFence != fence {
                    do { try await Task.sleep(for: .seconds(nextReadSeconds)) } catch { return }
                    continue
                }
                page=nil
                if failure?.status == 410, failure?.code == "discovery_cursor_unavailable", !request.after.isEmpty {
                    retireDirectory()
                    return
                }
                if [401, 403, 409, 410].contains(failure?.status ?? 0) {
                    directoryFence = UUID(); trail = nil; profileTap = nil
                }
                if failure?.status == 409 {
                    pageError="Discovery settings changed. Refresh settings before continuing."
                    pageIdentity=request
                    return
                }
                pageError="Couldn’t load people for this search.";pageIdentity=request
            }
            do{try await Task.sleep(for:.seconds(nextReadSeconds))}catch{return}
        }
    }
    private func reviewProfile(_ peer: String, in query: ExploreQuery, spotlight: Bool) {
        let now = ContinuousClock().now
        guard showingProfileReview, profileTap == nil, browseKey == query, pageIdentity == query,
              let shown = page, shown.isDisplayable(at: now) else { return }
        let candidates = people(onSpotlight: spotlight, in: shown, at: now)
        guard candidates.contains(where: { $0.id == peer }) else { return }
        profileError = nil
        let tap = ExploreTap(query: query, peer: peer, spotlight: spotlight,
                             navigation: session.roomNavigationGeneration)
        directoryFence = tap.token
        profileTap = tap
    }

    private func confirmProfileTap(_ tap: ExploreTap?) async {
        guard let tap else { return }
        let query = tap.query, client = session.api
        defer { if profileTap == tap { profileTap = nil } }
        func eligible() -> Bool {
            showingProfileReview && session.roomNavigationGeneration == tap.navigation &&
                current(query.epoch, client) && browseKey == query && profileTap == tap && directoryFence == tap.token
        }
        guard eligible() else { return }
        do {
            let result = try await client.anuxeveDiscover(scope: query.scope, query: query.text, after: query.after,
                                                          inRegion: query.region, proofRevision: query.proofRevision)
            guard eligible() else { return }
            page = result; pageIdentity = query; pageError = nil
            let now = ContinuousClock().now
            let candidates = people(onSpotlight: tap.spotlight, in: result, at: now)
            if !result.isDisplayable(at: now) {
                profileError = ExploreNotice(tap: tap, kind: .unconfirmed)
            } else if let latest = candidates.first(where: { $0.id == tap.peer }) {
                if eligible() { onProfile(latest) }
            } else {
                profileError = ExploreNotice(tap: tap, kind: .removed)
            }
        } catch {
            guard eligible() else { return }
            let refusal = error as? PulseAPIClient.Failure
            if [401, 403, 409, 410].contains(refusal?.status ?? 0) {
                directoryFence = UUID(); trail = nil; page = nil; pageIdentity = query
            }
            if !query.after.isEmpty, refusal?.status == 410, refusal?.code == "discovery_cursor_unavailable" {
                retireDirectory()
            } else if [401, 403, 409, 410].contains(refusal?.status ?? 0) {
                page = nil; pageIdentity = query
                pageError = "Discovery settings changed. Refresh settings before continuing."
            } else {
                profileError = ExploreNotice(tap: tap, kind: .unconfirmed)
            }
        }
    }

    private func save() async{
        guard let pref=saveIntent,currentSettings,scenePhase == .active,confirmed?.revision==pref.revision else{
            if !Task.isCancelled{saveIntent=nil}
            return
        }
        settingsRead=UUID();saveError=nil
        let gen=session.sessionGeneration,client=session.api
        defer{if current(gen,client),saveIntent==pref{saveIntent=nil}}
        do{
            var submitted=pref
            if supportsRegionFilter,pref.visibility=="global" {
                submitted.worldwideRegion=(pref.worldwideRegion ?? "").trimmingCharacters(in:.whitespacesAndNewlines)
            }
            let r=try await client.anuxeveDiscoverySave(submitted,reviewedOperation:supportsSaveProof){
                current(gen,client)&&opened&&scenePhase == .active&&currentSettings&&saveIntent==pref
            }
            guard current(gen,client),scenePhase == .active,saveIntent==pref else{return}
            confirmed=r.preference;supportsRegionFilter=r.canShareWorldwideRegion==true;supportsSaveProof=r.saveOperationVersion==1
            requiresProof=requiresProof || r.resultProofVersion==1
            draft=nil;saveError=nil;error=nil;page=nil;query="";input="";after="";regionInput="";regionQuery=nil
        }catch{
            if current(gen,client){
                await load()
                if current(gen,client){saveError=privacySaveUnconfirmed}
            }
        }
    }
}


private struct GlobalChatPresentationScope: Hashable {
 let epoch: UUID
 let owner: String
 let gateway: URL
 let credential: String
}

@MainActor
struct AnuxeveGlobalChatPanel:View{
 @ObservedObject var session:PulseSession
 let canPresent: @MainActor () -> Bool
 var body: some View {
  if let owner=session.viewer?.id,session.api.userId==owner,
     let credential=session.api.authToken,!credential.isEmpty {
   let scope=GlobalChatPresentationScope(epoch:session.sessionGeneration,owner:owner,gateway:session.api.baseURL,credential:credential)
   ScopedAnuxeveGlobalChatPanel(session:session,scope:scope,canPresent:canPresent).id(scope)
  }
 }
}

@MainActor
private struct ScopedAnuxeveGlobalChatPanel:View {
 @ObservedObject var session:PulseSession
 @ObservedObject private var appLock = PulseAppLock.shared
 let scope:GlobalChatPresentationScope
 let canPresent: @MainActor () -> Bool
 @Environment(\.scenePhase) private var scenePhase
 @State private var mounted=false
 @State private var visit=UUID()
 @State private var opened=false
 @State private var page:AnuxeveGlobalPage?
 @State private var pageDeadline:ContinuousClock.Instant?
 @State private var before=""
 @State private var newerCursors:[String]=[]
 @State private var revision=0
 @State private var pageError:String?
 @State private var actionError:String?
 @State private var notice:String?
 @State private var draft=""
 @State private var sendKey:String?
 private struct VisitWork<Value: Equatable & Sendable>: Equatable, Sendable {
  let id = UUID()
  let visit: UUID
  let value: Value
 }
 @State private var intent:VisitWork<AnuxeveGlobalAction>?
 @State private var removeReview:VisitWork<String>?
 @State private var pendingSend:String?
 @State private var leaveReview:VisitWork<GlobalMembershipIntent>?
 @State private var pendingMembership:GlobalMembershipIntent?
 @State private var restoredMembershipCheck:GlobalMembershipIntent?
 @State private var membershipReady=false
 @State private var membershipLoadDeferred=false
 @State private var membershipError:String?
 @State private var membershipRetry=0
 private struct MembershipWork:Equatable,Sendable {
  let intent:GlobalMembershipIntent
  let send:Bool
  var cancel:Bool=false
 }
 @State private var membershipWork:VisitWork<MembershipWork>?
 @State private var trackingReady=false
 @State private var trackingLoadDeferred=false
 @State private var trackingError:String?
 @State private var trackingRevision=0
 private struct GlobalSendResolution:Equatable,Sendable {
  let clientId:String
  let cancel:Bool
 }
 @State private var recoveryCheck:VisitWork<GlobalSendResolution>?
 @State private var cancelReview:VisitWork<String>?
 @State private var confirmedPost:String?
 private var busy:Bool{intent != nil || recoveryCheck != nil || membershipWork != nil}
 private var journal:PulseGlobalSendJournal{.init(owner:scope.owner,gateway:scope.gateway)}
 private var membershipJournal:PulseGlobalMembershipJournal{.init(owner:scope.owner,gateway:scope.gateway)}
 private var visible: Bool {
  mounted && !appLock.needsLock && scenePhase == .active && session.isForeground &&
   UIApplication.shared.applicationState == .active && canPresent()
 }
 private func retireVisit() {
  visit = UUID()
  page=nil;pageDeadline=nil;pageError=nil;actionError=nil;notice=nil;confirmedPost=nil
  removeReview=nil;cancelReview=nil;leaveReview=nil
  membershipReady=false;membershipLoadDeferred=false;restoredMembershipCheck=nil;membershipError=nil
  trackingReady=false;trackingLoadDeferred=false;trackingError=nil
 }
 private func finishedWork(_ ended:UUID) {
  // A result from the former visit may have recorded an intent or completed.
  // The current reader can observe the durable receipt, never resend it here.
  guard opened,visible else{return}
  if ended != visit || membershipLoadDeferred { membershipRetry+=1 }
  if ended != visit || trackingLoadDeferred { trackingRevision+=1 }
 }
 private func queue<Value:Equatable & Sendable>(_ value:Value, from selected:UUID)->VisitWork<Value>? {
  guard !busy, owns(session.api,from:selected) else { return nil }
  return VisitWork(visit:selected,value:value)
 }
 private func beginMembership(_ join:Bool, from selected:UUID) {
  guard !busy,pendingMembership==nil,membershipReady,let state=freshPage(from:selected)?.membership,
        state.joined != join,!join || !state.suspended else{return}
  let intent=GlobalMembershipIntent(join:join,rulesVersion:state.rulesVersion,
      reviewedRevision:state.revision,operationId:UUID().uuidString.lowercased())
  if let work=queue(MembershipWork(intent:intent,send:true),from:selected){membershipWork=work}
 }
 private func queueMembership(_ choice:GlobalMembershipIntent,send:Bool,cancel:Bool=false,from selected:UUID) {
  guard pendingMembership==choice,
        let work=queue(MembershipWork(intent:choice,send:send,cancel:cancel),from:selected) else{return}
  membershipWork=work
 }
 private func reconcileMembership(_ work:VisitWork<MembershipWork>?) async {
  let api=session.api
  guard let work else{return}
  defer{if sameScope(api),membershipWork==work{membershipWork=nil;finishedWork(work.visit)}}
  guard owns(api,from:work.visit),membershipReady,membershipWork==work else{return}
  let request=work.value
  var intent=request.intent
  let newChoice=pendingMembership==nil
  guard newChoice ? (request.send && !request.cancel) : pendingMembership==intent else{return}
  if request.cancel { intent.cancelRequested=true }
  membershipError=nil;notice=nil
  do{
   if request.send {
    try membershipJournal.record(intent)
    pendingMembership=intent
   }
   let exact = intent
   guard owns(api,from:work.visit),membershipWork==work else{return}
   let submitted:GlobalMembershipReceipt?
   if request.send {
    do {
     submitted=try await api.changeGlobalMembership(exact,cancel:exact.cancelRequested==true,mayDispatch:{
      guard owns(api,from:work.visit),membershipWork==work,pendingMembership==exact else{return false}
      if !newChoice { return true }
      guard let fresh=freshPage(from:work.visit)?.membership else{return false}
      return fresh.revision==exact.reviewedRevision && fresh.rulesVersion==exact.rulesVersion &&
       fresh.joined != exact.join && (!exact.join || !fresh.suspended)
     })
    }catch is CancellationError{throw CancellationError()}
    catch{submitted=nil}
   }else{submitted=nil}
   guard owns(api,from:work.visit),membershipWork==work else{return}
   let observed:GlobalMembershipReceipt
   if let submitted { observed=submitted }
   else {
    observed=try await api.globalMembership(mayDispatch:{
     owns(api,from:work.visit)&&membershipWork==work&&pendingMembership==exact
    })
   }
   guard owns(api,from:work.visit),pendingMembership==exact,membershipWork==work else{return}
   if observed.confirms(owner:scope.owner,intent:intent) {
    try membershipJournal.remove(intent);pendingMembership=nil
    if observed.cancelled != true && !intent.join {draft="";sendKey=nil}
    latest();revision+=1
    if observed.cancelled==true{notice="Pending membership change cancelled."}
    else if intent.cancelRequested==true{notice="The membership change had already been applied."}
    else{notice=intent.join ? "Joined Global Chat." : "Left Global Chat."}
   }else if observed.revision != intent.reviewedRevision {
    try membershipJournal.remove(intent);pendingMembership=nil;latest();revision+=1
    membershipError="Membership changed. Review the current choice before trying again."
   }else{
    membershipError=intent.cancelRequested==true ?
        "Cancellation isn’t confirmed. Check again or retry cancellation." :
        "Membership change isn’t confirmed. Check again or retry the same choice."
   }
  }catch is CancellationError{return}
  catch{if owns(api,from:work.visit){membershipError="Couldn’t confirm the membership choice. Check again."}}
 }
 private func freshPage(from selected:UUID)->AnuxeveGlobalPage? {
  guard owns(session.api,from:selected),let deadline=pageDeadline,deadline > ContinuousClock().now else{return nil}
  return page
 }
 private func hasExactDraft(_ key: String) -> Bool {
    key == sendKey && !AnuxeveGlobalText.trimmed(draft).isEmpty
 }

 private func mayDispatch(_ action:AnuxeveGlobalAction, from selected:UUID)->Bool {
  guard let reviewed=freshPage(from:selected),!reviewed.suspended,reviewed.joined else{return false}
  switch action.action {
  case "send":return membershipReady && pendingMembership==nil && trackingReady &&
   action.clientId != nil && action.clientId == sendKey &&
   (pendingSend==nil || pendingSend==action.clientId) && AnuxeveGlobalText.trimmed(draft)==action.content
  case "report":return reviewed.messages.contains{$0.id==action.messageId && $0.authorId != scope.owner}
  case "remove":return reviewed.canRemoveOwnMessages==true &&
      reviewed.messages.contains{$0.id==action.messageId && $0.authorId==scope.owner}
  default:return false
  }
 }

 var body:some View{
  let shownVisit = visit
  VStack(alignment:.leading,spacing:12){
   if visible {
   Button(opened ? "Close Global Chat":"Global Chat"){
    guard shownVisit==visit,visible,sameScope(session.api),!busy else{return}
    opened.toggle()
    if !opened{retireVisit();latest()}
   }.disabled(busy)
   if opened{
    if let pageError{Text(pageError).font(.caption).foregroundStyle(.red)}
    if let actionError{Text(actionError).font(.caption).foregroundStyle(.red)}
    if let notice{Text(notice).font(.caption).foregroundStyle(.secondary)}
    if let trackingError{Text(trackingError).font(.caption).foregroundStyle(.red)}
    if let membershipError{Text(membershipError).font(.caption).foregroundStyle(.red)}
    if !membershipReady,membershipError != nil {
     Button("Reload membership recovery"){membershipRetry+=1}.disabled(busy)
    }
    if let choice=pendingMembership {
     Text(choice.join ? "A request to join is being tracked." : "A request to leave is being tracked.").font(.caption)
     Button("Check membership"){queueMembership(choice,send:false,from:shownVisit)}.disabled(busy)
     if choice.cancelRequested==true {
      Button("Retry cancellation"){queueMembership(choice,send:true,from:shownVisit)}.disabled(busy)
     }else{
      Button("Retry same choice"){queueMembership(choice,send:true,from:shownVisit)}.disabled(busy)
      Button("Cancel pending change"){queueMembership(choice,send:true,cancel:true,from:shownVisit)}.disabled(busy)
     }
    }
    if !trackingReady,trackingError != nil{
     Button("Reload recovery"){trackingRevision+=1}.disabled(busy)
    }
    if let pendingSend{
     Text(hasExactDraft(pendingSend) ? "Checking whether this message reached Global Chat. Your text is still here."
        : "The previous send is tracked, but its text wasn’t saved. Check the receipt or cancel if not sent before posting a replacement.").font(.caption)
     Button("Check previous send") {
      if self.pendingSend==pendingSend,
         let work=queue(GlobalSendResolution(clientId:pendingSend,cancel:false),from:shownVisit){recoveryCheck=work}
     }.disabled(busy)
     Button("Cancel if not sent") {
      if self.pendingSend==pendingSend,let review=queue(pendingSend,from:shownVisit){cancelReview=review}
     }.disabled(busy)
      .confirmationDialog("Cancel this public send?",isPresented:Binding(
       get:{cancelReview != nil},set:{if !$0,cancelReview?.visit==shownVisit{cancelReview=nil}}
      ),titleVisibility:.visible,presenting:cancelReview){ review in
       Button("Cancel if not sent",role:.destructive){
        guard cancelReview==review,self.pendingSend==review.value,
              let work=queue(GlobalSendResolution(clientId:review.value,cancel:true),from:review.visit) else{return}
        cancelReview=nil;recoveryCheck=work
       }
       Button("Keep tracking",role:.cancel){if cancelReview==review{cancelReview=nil}}
      }message:{_ in Text("If it hasn’t published, this prevents it from being sent. If it already published, the message stays visible.")}
    }
    if !before.isEmpty {
     HStack {
      Button("Latest"){if owns(session.api,from:shownVisit)&&(!busy){latest()}}.disabled(busy)
      if !newerCursors.isEmpty{Button("Newer messages"){if owns(session.api,from:shownVisit)&&(!busy){newer()}}.disabled(busy)}
     }
     .buttonStyle(.borderless)
    }
    if let p=freshPage(from:shownVisit){
     if !p.joined{
      Text("Global Chat").font(.headline)
      Text("Your display name, username and messages are visible to joined members. Do not share private information, harass others or post spam. Leaving does not erase published messages.").font(.caption)
      if p.membership==nil{Text("This server doesn’t support reviewed membership changes.").font(.caption)}
      Button("Accept rules and join"){beginMembership(true,from:shownVisit)}.buttonStyle(.borderedProminent)
       .disabled(p.suspended || busy || p.membership==nil || !membershipReady || pendingMembership != nil)
      if p.suspended{Text("Your access is suspended.")}
     }else{
      HStack{
       Text("Global Chat").font(.headline);Spacer()
       Button("Leave", role: .destructive) {
        guard let latest = freshPage(from:shownVisit)?.membership, latest.joined else { return }
        let choice=GlobalMembershipIntent(join:false,rulesVersion:latest.rulesVersion,
            reviewedRevision:latest.revision,operationId:UUID().uuidString.lowercased())
        if let review=queue(choice,from:shownVisit){leaveReview=review}
       }
       .disabled(busy || p.membership == nil || !membershipReady || pendingMembership != nil || !trackingReady || pendingSend != nil)
      }
      if p.membership==nil{Text("This server doesn’t support reviewed membership changes.").font(.caption)}
      if p.suspended {
       Text("Feed access is suspended.")
      } else {
       GlobalChatTimeline(page:p,owner:scope.owner,latest:before.isEmpty,busy:busy,confirmedPost:confirmedPost,
          fresh:{freshPage(from:shownVisit)},report:{id,reason in
           if let work=queue(AnuxeveGlobalAction(action:"report",messageId:id,reason:reason),from:shownVisit){intent=work}
          },remove:{id in
           if let review=queue(id,from:shownVisit){removeReview=review;actionError=nil}
          })
        .id(before)
      }
      if let cursor=p.nextCursor{Button("Older messages"){if freshPage(from:shownVisit)?.nextCursor==cursor{older(cursor)}}.disabled(busy)}
      if !p.suspended, pendingSend.map(hasExactDraft) ?? true {
       let content=AnuxeveGlobalText.trimmed(draft)
       TextField("Public message",text:Binding(get:{draft},set:{
        guard owns(session.api,from:shownVisit),!busy,trackingReady,pendingSend==nil,
              membershipReady,pendingMembership==nil else{return}
        let clipped=AnuxeveGlobalText.clip($0)
        if AnuxeveGlobalText.trimmed(clipped) != content {sendKey=nil;actionError=nil}
        draft=clipped
       }),axis:.vertical).textFieldStyle(.roundedBorder).disabled(busy || !trackingReady || pendingSend != nil || !membershipReady || pendingMembership != nil)
       Text("\(AnuxeveGlobalText.count(draft)) / \(AnuxeveGlobalText.limit)").font(.caption)
       Button(busy ? "Confirming…" : pendingSend == nil ? "Send" : "Retry same message"){
        guard owns(session.api,from:shownVisit),!busy,AnuxeveGlobalText.trimmed(draft)==content else{return}
        let key=sendKey ?? UUID().uuidString.lowercased();sendKey=key
        if let work=queue(AnuxeveGlobalAction(action:"send",content:content,clientId:key),from:shownVisit){intent=work}
       }.buttonStyle(.borderedProminent)
        .disabled(busy || !trackingReady || !membershipReady || pendingMembership != nil || content.isEmpty || (pendingSend != nil && pendingSend != sendKey))
      }
     }
    }else if pageError==nil{ProgressView()}else{Button("Retry feed"){if owns(session.api,from:shownVisit){revision+=1}}}
   }
   }
  }
  .padding(.vertical, 10)
  .padding(.horizontal, 12)
  .emberCard(radius: 18)
  .tint(PulseTheme.accent)
  .alert("Leave Global Chat?", isPresented: Binding(
    get: { leaveReview != nil }, set: { if !$0,leaveReview?.visit==shownVisit { leaveReview = nil } }
  ), presenting: leaveReview) { review in
    Button("Leave Global Chat", role: .destructive) {
      guard leaveReview==review,owns(session.api,from:review.visit),!busy else{return}
      leaveReview = nil
      let reviewed=review.value
      guard membershipReady, pendingMembership == nil, trackingReady, pendingSend == nil,
            let latest = freshPage(from:review.visit)?.membership, latest.joined,
            latest.revision == reviewed.reviewedRevision, latest.rulesVersion == reviewed.rulesVersion else {
        membershipError = "Your access changed. Review the current feed before leaving."
        return
      }
      if let work=queue(MembershipWork(intent:reviewed,send:true),from:review.visit){membershipWork=work}
    }
    Button("Stay", role: .cancel) { if leaveReview==review{leaveReview=nil} }
  } message: { _ in
    Text("You’ll stop seeing the feed. Your published messages stay visible to members. You can join again later.")
  }
  .confirmationDialog("Remove your public message?", isPresented: Binding(
   get:{removeReview != nil},set:{if !$0,removeReview?.visit==shownVisit{removeReview=nil}}
  ), titleVisibility:.visible,presenting:removeReview){review in
   Button("Remove",role:.destructive){
    guard removeReview==review,
          let work=queue(AnuxeveGlobalAction(action:"remove",messageId:review.value),from:review.visit) else{return}
    removeReview=nil;intent=work
   }
   Button("Cancel",role:.cancel){if removeReview==review{removeReview=nil}}
  } message:{_ in
   Text("It will no longer be visible in Global Chat. Existing reports are retained.")
  }
  .onAppear{mounted=true}
  .onDisappear{mounted=false;retireVisit()}
  .onChange(of:visible){_,presented in if !presented{retireVisit()} }
  .onReceive(NotificationCenter.default.publisher(for:UIApplication.willResignActiveNotification)){_ in retireVisit()}
  .task(id:pageDeadline) {
   guard let deadline=pageDeadline else{return}
   let clock=ContinuousClock()
   do{try await clock.sleep(until:deadline,tolerance:.zero)}catch{return}
   guard owns(session.api,from:shownVisit),pageDeadline==deadline else{return}
   page=nil;pageDeadline=nil;removeReview=nil
   pageError="Feed access needs a fresh confirmation."
  }
  .task(id:membershipWork){await reconcileMembership(membershipWork)}
  .task(id:"\(opened):\(membershipRetry):\(visible):\(shownVisit)"){
   guard owns(session.api,from:shownVisit) else{return}
   if busy{membershipLoadDeferred=true;return}
   membershipLoadDeferred=false
   membershipReady=false;pendingMembership=nil;restoredMembershipCheck=nil
   membershipError=nil
   do {
    let saved=try membershipJournal.pending()
    pendingMembership=saved;membershipReady=true
    restoredMembershipCheck=saved
   } catch { membershipError="Couldn’t load membership recovery." }
  }
  .task(id:"\(opened):\(visible):\(shownVisit):\(restoredMembershipCheck?.operationId ?? ""):\(membershipReady):\(trackingReady):\(busy)") {
   // One signed observation of this restored operation; never resend it here.
   guard owns(session.api,from:shownVisit),membershipReady,trackingReady,!busy,
         let saved=restoredMembershipCheck,pendingMembership==saved else{return}
   restoredMembershipCheck=nil
   queueMembership(saved,send:false,from:shownVisit)
  }
  .task(id:"\(opened):\(trackingRevision):\(visible):\(shownVisit)"){
   let api=session.api
   guard owns(api,from:shownVisit) else{return}
   if busy{trackingLoadDeferred=true;return}
   trackingLoadDeferred=false
   trackingReady=false;trackingError=nil
   do {
    pendingSend=try journal.pending();trackingReady=true
    if let key=pendingSend, !hasExactDraft(key), recoveryCheck==nil {
     if let work=queue(GlobalSendResolution(clientId:key,cancel:false),from:shownVisit){recoveryCheck=work}
    }
   }
   catch{trackingError="Couldn’t read public-send recovery. No new message was sent."}
  }
  .task(id:"\(opened):\(before):\(revision):\(busy):\(visible):\(shownVisit)"){
   let api=session.api,cursor=before
   var failures=0
   while owns(api,from:shownVisit) && !busy && before==cursor {
    do{
     let started=ContinuousClock().now
     let r=try await api.anuxeveGlobalPage(before:cursor,known:freshPage(from:shownVisit),mayDispatch:{
      owns(api,from:shownVisit)&&(!busy)&&before==cursor
     })
     guard owns(api,from:shownVisit),!busy,before==cursor else{return}
     if let r {
      let deadline=started.advanced(by:.seconds(r.joined && !r.suspended ? 12 : 25))
      if deadline > ContinuousClock().now {
       page=r;pageDeadline=deadline;pageError=nil;failures=0
      }else{
       page=nil;pageDeadline=nil;pageError="Feed access needs a fresh confirmation.";failures=min(failures+1,3)
      }
     }else{
      page=nil;pageDeadline=nil;pageError="Global Chat is not available.";failures=min(failures+1,3)
     }
    }catch is CancellationError{return}
    catch{
     guard owns(api,from:shownVisit),!busy,before==cursor else{return}
     page=nil;pageDeadline=nil;pageError="Global Chat unavailable.";failures=min(failures+1,3)
    }
    if let review=removeReview,page?.messages.contains(where:{$0.id==review.value}) != true {removeReview=nil}
    let seconds=failures>0 ? (5 << (failures-1)) : (page?.joined==true&&page?.suspended==false ? 5:15)
    do{try await Task.sleep(nanoseconds:UInt64(seconds)*1_000_000_000)}catch{return}
   }
  }
  .task(id:intent){
   let api=session.api
   guard let work=intent else{return}
   defer{if sameScope(api),intent==work{intent=nil;finishedWork(work.visit)}}
   guard owns(api,from:work.visit) else{return}
   let action=work.value
   actionError=nil;notice=nil
   guard mayDispatch(action,from:work.visit) else{actionError="Refresh the feed before trying again.";return}
   if action.action=="send"{
    guard trackingReady,let key=action.clientId,pendingSend==nil||pendingSend==key else{return}
    do{try journal.record(key);pendingSend=key}
    catch{
     trackingReady=false;trackingError="Couldn’t save public-send recovery. Nothing was sent."
     return
    }
   }
   guard owns(api,from:work.visit),intent==work else{return}
   do{
    var actionReceipt: AnuxeveGlobalReceipt?
    do { actionReceipt = try await api.anuxeveGlobalAction(action,mayDispatch:{
     owns(api,from:work.visit)&&intent==work&&mayDispatch(action,from:work.visit)
    }) }
    catch is CancellationError { throw CancellationError() }
    catch {
        guard owns(api,from:work.visit),["remove","report"].contains(action.action),
              (try? await api.anuxeveGlobalModerationReceipt(action,mayDispatch:{
               owns(api,from:work.visit)&&intent==work
              }))==true,owns(api,from:work.visit) else { throw error }
    }
    guard owns(api,from:work.visit),intent==work else{return}
    if action.action=="send",let key=action.clientId{
     do{try journal.remove(key);pendingSend=nil}
     catch{trackingError="Message sent. Check the saved receipt to clear recovery."}
     confirmedPost=actionReceipt?.message?.id
     draft="";sendKey=nil;latest();notice="Published to Global Chat."
    }
    if action.action=="leave"{draft="";sendKey=nil;latest()}
    if action.action=="join"{latest()}
    if action.action=="report"{notice="Report received."}
    if action.action=="remove",let id=action.messageId{
     page=page?.removingMessage(id)
     if confirmedPost==id { confirmedPost=nil }
     removeReview=nil
     notice="Message removed from Global Chat."
    }
    revision+=1
   }catch is CancellationError{return}
   catch{
    if owns(api,from:work.visit) {
     actionError=(error as? PulseAPIClient.Failure)?.message ?? "Action not confirmed. Retry the same request."
    }
   }
  }
  .task(id:recoveryCheck){
   let api=session.api
   guard let work=recoveryCheck else{return}
   defer{if sameScope(api),recoveryCheck==work{recoveryCheck=nil;finishedWork(work.visit)}}
   let request=work.value,key=request.clientId
   guard key==pendingSend,owns(api,from:work.visit) else{return}
   trackingError=nil;notice=nil
   do{
    let proof:AnuxeveGlobalSendReceipt
    if request.cancel{
     do {proof=try await api.cancelAnuxeveGlobalSend(clientId:key,mayDispatch:{
      owns(api,from:work.visit)&&recoveryCheck==work&&pendingSend==key
     })}
     catch is CancellationError {throw CancellationError()}
     catch {
      guard owns(api,from:work.visit),pendingSend==key else{return}
      // Confirm a lost acknowledgement without repeating the mutation.
      proof=try await api.anuxeveGlobalSendReceipt(clientId:key,mayDispatch:{
       owns(api,from:work.visit)&&recoveryCheck==work&&pendingSend==key
      })
     }
    }else{
     proof=try await api.anuxeveGlobalSendReceipt(clientId:key,mayDispatch:{
      owns(api,from:work.visit)&&recoveryCheck==work&&pendingSend==key
     })
    }
    guard owns(api,from:work.visit),recoveryCheck==work,pendingSend==key else{return}
    if proof.state=="notObserved"{
     if request.cancel{trackingError="Cancellation not confirmed. The earlier send is still tracked."}
     else {
      notice=hasExactDraft(key) ? "No receipt yet. You can retry the exact text or cancel if not sent."
        : "No receipt yet. Cancel if not sent before writing a replacement."
     }
    }else{
     try journal.remove(key);pendingSend=nil
     if sendKey==key{if proof.state != "cancelled"{draft=""};sendKey=nil}
     confirmedPost=proof.state == "published" ? proof.messageId : nil
     if confirmedPost != nil { latest() }
     switch proof.state {
     case "cancelled":notice="The previous send was cancelled before publishing."
     case "removed":notice="The previous message was sent and later removed."
     default:notice="The previous message was already published. It was not removed."
     }
     revision+=1
    }
   }catch is CancellationError{return}
   catch{if owns(api,from:work.visit){
    trackingError=request.cancel ? "Couldn’t confirm cancellation. The earlier send is still tracked."
     : "Couldn’t confirm the previous send. It’s still tracked."
   }}
  }
 }
 private func navigate(_ cursor:String){before=cursor;page=nil;pageDeadline=nil;pageError=nil;removeReview=nil;cancelReview=nil}
 private func latest(){newerCursors=[];navigate("")}
 private func older(_ cursor:String){
  guard cursor != before else {return}
  newerCursors=Array((newerCursors+[before]).suffix(100))
  navigate(cursor)
 }
 private func newer(){
  guard let previous=newerCursors.popLast() else {latest();return}
  navigate(previous)
 }
 private func sameScope(_ api:PulseAPIClient)->Bool{
  session.sessionGeneration==scope.epoch && session.viewer?.id==scope.owner &&
   api.userId==scope.owner && api.baseURL==scope.gateway && session.api.baseURL==scope.gateway &&
   api.authToken==scope.credential && session.api.authToken==scope.credential
 }
 private func owns(_ api:PulseAPIClient,from selected:UUID)->Bool{
  !Task.isCancelled && selected==visit && opened && visible && sameScope(api)
 }
}

@MainActor
private struct DiscoveryBoostControl: View {
    @ObservedObject var session: PulseSession
    let gatewayAPI: PulseAPIClient
    let ownerEpoch: UUID
    let savedRevision: Int
    let canPresent: @MainActor () -> Bool
    let onChanged: () -> Void
    @ObservedObject private var appLock = PulseAppLock.shared
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.dynamicTypeSize) private var textSize
    @State private var mounted = false
    @State private var snapshot: Snapshot?
    @State private var pending: Attempt?
    @State private var work: Attempt?
    @State private var review: Confirmation?
    @State private var visit = UUID()
    @State private var refresh = UUID()
    @State private var error: String?

    private struct Review: Hashable, Sendable {
        let boost: Int, discovery: Int?
        init(boost: Int, discovery: Int?) { self.boost = boost; self.discovery = discovery }
        init(_ state: DiscoveryBoostReceipt) { self.init(boost: state.revision, discovery: state.discoveryRevision) }
    }
    private struct Confirmation {
        let review: Review
        let id = UUID()
    }
    private struct Attempt: Hashable, Sendable {
        let active: Bool, review: Review, id: String, visit: UUID
    }
    private struct Snapshot {
        let id = UUID()
        let receipt: DiscoveryBoostReceipt
        let deadline: ContinuousClock.Instant?
        init(_ receipt: DiscoveryBoostReceipt, requestedAt: ContinuousClock.Instant) {
            self.receipt = receipt
            // Anchor the signed duration to request start, not the phone wall
            // clock or response arrival, so a slow read cannot extend the boost.
            if let now = PulseFormat.date(receipt.serverTime), let end = receipt.activeUntil.flatMap(PulseFormat.date) {
                deadline = requestedAt.advanced(by: .milliseconds(Int(end.timeIntervalSince(now) * 1000)))
            } else { deadline = nil }
        }
        var isFresh: Bool { deadline.map { ContinuousClock().now < $0 } ?? true }
    }
    private struct Poll: Hashable {
        let visit: UUID, refresh: UUID, visible: Bool, working: Bool
    }

    private var visible: Bool {
        mounted && !appLock.needsLock && scenePhase == .active && session.isForeground &&
            UIApplication.shared.applicationState == .active && canPresent() && session.sessionGeneration == ownerEpoch && session.viewer?.id == gatewayAPI.userId &&
            session.api.baseURL == gatewayAPI.baseURL && session.api.authToken == gatewayAPI.authToken &&
            gatewayAPI.authToken?.isEmpty == false
    }
    private func owns(_ stamp: UUID) -> Bool { !Task.isCancelled && visit == stamp && visible }
    private func retireVisit() {
        visit = UUID(); snapshot = nil; review = nil; error = nil
        // Leave a possibly dispatched PATCH alone. Only GET on return.
    }
    private func accept(_ receipt: DiscoveryBoostReceipt?, started: ContinuousClock.Instant) {
        let next = receipt.map { Snapshot($0, requestedAt: started) }
        snapshot = next?.isFresh == true ? next : nil
        if let receipt = snapshot?.receipt, receipt.canStart, review?.review == Review(receipt) { return }
        review = nil
    }
    private func permits(_ active: Bool, _ expected: Review) -> Bool {
        guard let snapshot, snapshot.isFresh, snapshot.receipt.eligible, Review(snapshot.receipt) == expected else { return false }
        return active ? snapshot.receipt.discoveryRevision == savedRevision && snapshot.receipt.canStart : snapshot.receipt.active
    }

    var body: some View {
        let shownVisit = visit
        let shown = snapshot
        let poll = Poll(visit: shownVisit, refresh: refresh, visible: visible, working: work != nil)
        return VStack(alignment: .leading, spacing: 5) {
            if visible {
                if let shown, shown.isFresh, shown.receipt.eligible {
                    let info = shown.receipt, expected = Review(shown.receipt)
                    Text("Worldwide boost").font(.subheadline.weight(.semibold))
                    if info.active {
                        Text("Your free spotlight is active.").font(.caption)
                        Button("End boost") { update(false, reviewed: expected, stamp: shownVisit) }.disabled(work != nil)
                    } else if let prompt = review, prompt.review == expected, permits(true, expected) {
                        Text("Your profile can appear in Worldwide spotlights for 30 minutes, at no cost. You can end it any time.")
                            .font(.caption)
                        let actions = textSize.isAccessibilitySize ? AnyLayout(VStackLayout(alignment: .leading, spacing: 8))
                            : AnyLayout(HStackLayout(spacing: 12))
                        actions {
                            Button("Start boost") {
                                guard owns(shownVisit), review?.id == prompt.id else { return }
                                review = nil
                                update(true, reviewed: prompt.review, stamp: shownVisit)
                            }.disabled(work != nil)
                            Button("Cancel", role: .cancel) {
                                if review?.id == prompt.id { review = nil }
                            }
                        }
                    } else if permits(true, expected) {
                        Button("Boost for 30 minutes") {
                            if owns(shownVisit), work == nil, permits(true, expected) { review = Confirmation(review: expected) }
                        }.disabled(work != nil)
                    } else if info.discoveryRevision == nil {
                        Text("Starting a boost isn’t available on this server.").font(.caption)
                    } else if info.discoveryRevision == savedRevision {
                        Text("Your next free boost is available 24 hours after your last start.").font(.caption)
                    }
                }
                if work != nil { ProgressView() }
                if let error { Text(error).font(.caption).foregroundStyle(.secondary) }
            }
        }
        .onAppear { mounted = true }
        .onDisappear { mounted = false; retireVisit() }
        .onChange(of: visible) { _, active in if !active { retireVisit() } }
        .onReceive(NotificationCenter.default.publisher(for: UIApplication.willResignActiveNotification)) { _ in retireVisit() }
        .task(id: shown?.id) {
            guard let shown, let deadline = shown.deadline else { return }
            do { try await ContinuousClock().sleep(until: deadline, tolerance: .zero) } catch { return }
            if owns(shownVisit), snapshot?.id == shown.id {
                snapshot = nil; review = nil; refresh = UUID()
            }
        }
        .task(id: poll) {
            guard poll.visible, !poll.working else { return }
            while owns(poll.visit), work == nil, refresh == poll.refresh {
                let started = ContinuousClock().now
                let fresh = try? await gatewayAPI.discoveryBoost()
                if owns(poll.visit), work == nil, refresh == poll.refresh { accept(fresh, started: started) }
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .task(id: work) {
            guard let attempt = work else { return }
            defer { if work == attempt { work = nil } }
            guard mayDispatch(attempt) else { return }
            let started = ContinuousClock().now
            do {
                let receipt = try await gatewayAPI.setDiscoveryBoost(active: attempt.active, revision: attempt.review.boost,
                    discoveryRevision: attempt.review.discovery, clientId: attempt.id, mayDispatch: {
                        mayDispatch(attempt)
                    })
                guard owns(attempt.visit), work == attempt else { return }
                pending = nil
                accept(receipt, started: started)
                onChanged()
            } catch is CancellationError {
                return
            } catch {
                if owns(attempt.visit), work == attempt {
                    snapshot = nil
                    self.error = "Boost wasn’t confirmed. Check its latest state before trying again."
                }
            }
        }
    }

    private func mayDispatch(_ attempt: Attempt) -> Bool {
        owns(attempt.visit) && work == attempt && permits(attempt.active, attempt.review)
    }
    private func update(_ active: Bool, reviewed: Review, stamp: UUID) {
        guard owns(stamp), work == nil, permits(active, reviewed) else { return }
        let reuse = pending.flatMap {
            $0.active == active && $0.review == reviewed ? $0.id : nil
        }
        let attempt = Attempt(active: active, review: reviewed,
                              id: reuse ?? UUID().uuidString.lowercased(), visit: stamp)
        pending = attempt; work = attempt; refresh = UUID(); error = nil
    }
}


/// Layout, not LazyVStack prefetch, determines whether the end of Global Chat is visible.
/// Only identifiers and rectangles travel through this preference; never bodies or names.
private struct GlobalViewportKey: PreferenceKey {
    static let defaultValue: [String: CGRect] = [:]
    static func reduce(value: inout [String: CGRect], nextValue: () -> [String: CGRect]) {
        value.merge(nextValue(), uniquingKeysWith: { _, latest in latest })
    }
}

@MainActor
private struct GlobalChatTimeline: View {
    let page: AnuxeveGlobalPage
    let owner: String
    let latest: Bool
    let busy: Bool
    let confirmedPost: String?
    let fresh: () -> AnuxeveGlobalPage?
    let report: (String, String) -> Void
    let remove: (String) -> Void
    @State private var viewportID = UUID()
    @State private var newestVisibleID: String?
    @State private var endVisible = true

    private var jumpTitle: String {
        guard let id = newestVisibleID, let count = page.messages.firstIndex(where: { $0.id == id }), count > 0
        else { return "Jump to newest" }
        return "\(count) newer · Jump to newest"
    }

    private func measure(_ id: String) -> some View {
        GeometryReader { geometry in
            Color.clear.preference(key: GlobalViewportKey.self, value: [id: geometry.frame(in: .named(viewportID))])
        }.allowsHitTesting(false)
    }

    private func updateViewport(_ frames: [String: CGRect]) {
        guard latest, let box = frames["viewport"], box.height > 0 else { return }
        let first = page.messages.first { message in
            guard let frame = frames[message.id] else { return false }
            return frame.maxY > box.minY && frame.minY < box.maxY
        }
        let end = frames["tail"].map { $0.maxY <= box.maxY + 1 && $0.maxY > box.minY } ?? false
        if newestVisibleID != first?.id { newestVisibleID = first?.id }
        if endVisible != end { endVisible = end }
    }

    var body: some View {
        ScrollViewReader { proxy in
            if latest, let post = confirmedPost, page.messages.contains(where: { $0.id == post && $0.authorId == owner }) {
                Button("Find my published post") {
                    guard latest, fresh()?.messages.contains(where: { $0.id == post && $0.authorId == owner }) == true else { return }
                    proxy.scrollTo(post, anchor: .center)
                }.disabled(busy)
            }
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    if page.messages.isEmpty { Text("No visible messages yet.").font(.caption) }
                    ForEach(Array(page.messages.reversed())) { message in
                        row(message).background { if latest { measure(message.id) } }.id(message.id)
                    }
                    Color.clear.frame(height: 1).background { if latest { measure("tail") } }.id("global-chat-newest")
                }
            }
            .defaultScrollAnchor(latest ? .bottom : .top)
            .frame(maxHeight: 360)
            .background { if latest { measure("viewport") } }
            .coordinateSpace(name: viewportID)
            .onPreferenceChange(GlobalViewportKey.self) { updateViewport($0) }
            if latest, !endVisible, !page.messages.isEmpty {
                Button(jumpTitle) {
                    guard !busy, let live = fresh(), live.joined, !live.suspended, !live.messages.isEmpty else { return }
                    proxy.scrollTo("global-chat-newest", anchor: .bottom)
                }.disabled(busy)
            }
        }
    }

    private func row(_ message: AnuxeveGlobalMessage) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(message.name + (message.username.map { " · @" + $0 } ?? ""))
                .font(.caption.weight(.semibold))
            if let stamp = PulseFormat.date(message.createdAt) {
                Text(stamp.formatted(date: .abbreviated, time: .shortened)).font(.caption2).foregroundStyle(.secondary)
            }
            if message.id == confirmedPost && message.authorId == owner {
                Text("Your confirmed post").font(.caption2.weight(.semibold)).foregroundStyle(PulseTheme.accent)
            }
            Text(message.content).font(.subheadline)
            if message.authorId != owner {
                Menu("Report") {
                    ForEach(["spam","harassment","unsafe","other"], id: \.self) { reason in
                        Button(reason.capitalized) {
                            guard !busy, let live = fresh(), live.joined, !live.suspended,
                                  live.messages.contains(where: { $0.id == message.id && $0.authorId != owner }) else { return }
                            report(message.id, reason)
                        }
                    }
                }.font(.caption).frame(minHeight: 44).disabled(busy)
            } else if page.canRemoveOwnMessages == true {
                Button("Remove", role: .destructive) {
                    guard !busy, let live = fresh(), live.joined, !live.suspended, live.canRemoveOwnMessages == true,
                          live.messages.contains(where: { $0.id == message.id && $0.authorId == owner }) else { return }
                    remove(message.id)
                }.font(.caption).frame(minHeight: 44).disabled(busy)
            }
            Divider()
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}
