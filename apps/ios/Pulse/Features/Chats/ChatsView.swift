import SwiftUI
import Combine

/// Navigation payload pushed onto any tab's NavigationStack.
struct RoomRoute: Hashable {
    let entryID = UUID()
    let conversation: WireConversationSummary
    /// Wave 1 - global-search jump target (scroll + flash after load).
    var jumpMessageId: String? = nil

    static func == (lhs: RoomRoute, rhs: RoomRoute) -> Bool {
        lhs.entryID == rhs.entryID && lhs.conversation.id == rhs.conversation.id && lhs.jumpMessageId == rhs.jumpMessageId
    }
    func hash(into hasher: inout Hasher) {
        hasher.combine(entryID)
        hasher.combine(conversation.id)
        hasher.combine(jumpMessageId)
    }
    /// Remove departed entries up to this acknowledged route, preserving newer
    /// navigation (including a later explicit re-entry to the same room).
    static func retiring(_ departed: RoomRoute, from path: [RoomRoute]) -> [RoomRoute] {
        guard let boundary = path.firstIndex(where: { $0.entryID == departed.entryID }) else { return path }
        return path.enumerated().compactMap { index, entry in
            index <= boundary && entry.conversation.id == departed.conversation.id ? nil : entry
        }
    }

}

/// Identifiable wrapper so `.sheet(item:)` can drive the row action sheet.
struct SheetTarget: Identifiable, Equatable {
    let conversation: WireConversationSummary
    var id: String { conversation.id }
}

/// One list row, fully resolved - the exact web ConversationRowData shape
/// (chats-row.tsx props) translated for the native row.
struct ChatRowModel: Identifiable {
    let conv: WireConversationSummary
    let id: String
    let name: String
    let time: String
    let previewText: String
    let previewPrefix: String
    let previewDeleted: Bool
    let draft: String?
    let unreadCount: Int
    let manualUnread: Bool
    let isGroup: Bool
    let dmName: String?
    let dmColor: String?
    let groupTitle: String
    let online: Bool
    let isPinned: Bool
    let isMuted: Bool
    let isArchived: Bool
    let typing: Bool
    let streakCount: Int
    let streakAtRisk: WireStreak?
    let streakLost: WireStreak?
    let photo: String?
    let memberCount: Int
    let isSelf: Bool

    var hasUnread: Bool { unreadCount > 0 || manualUnread }

    /// Search haystack - name, draft and the last non-deleted message body.
    func matches(query needle: String) -> Bool {
        let q = needle.lowercased()
        if name.lowercased().contains(q) { return true }
        if let draft, draft.lowercased().contains(q) { return true }
        if let last = conv.lastMessage, last.deletedAt == nil,
           last.content.lowercased().contains(q) { return true }
        return false
    }
}

// ─────────────────────────────────────────────────────────────
// Chats - the home screen. Custom header (normal + search modes),
// filter chips, stories row, folder rail, Note to Self, entry pills,
// pinned/All-chats sections, Telegram multi-select, swipe glass
// chips, action sheet, archived sub-page. 6s REST poll while visible.
// ─────────────────────────────────────────────────────────────
struct ChatsView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    var onGoContacts: () -> Void = {}
    var onGoProfile: () -> Void = {}
    // R25 - the dock More menu lives in the chats header now.
    var onGoSaved: () -> Void = {}
    var onGoStories: () -> Void = {}
    var onGoNotifications: () -> Void = {}
    var onGoSettings: () -> Void = {}
    /// Whether this tab is the visible one (dock-level tab switch).
    var isActive: Bool = true

    @StateObject private var viewModel = ChatsViewModel()
    @State private var path: [RoomRoute] = []
    // Section 14 item 1 - the one-shot back-stack restoration for this
    // composition (resets with the view identity on account switch).
    @State private var pathRestorationConsumed = false
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.colorScheme) private var colorScheme
    // Wave 4 - full-screen stories surfaces (rail is the entry point).
    @State private var storiesViewerPresent = false
    @State private var storiesViewerStart: String?
    @State private var composerPresent = false
    // R3-A items 9/10 - the header phone/compose buttons are LIVE chrome:
    // the calls page (CallsHistoryView) and the real new-chat composer
    // (the SAME NewChatSheet the dock's compose button hosts).
    @State private var callsOpen = false
    @State private var newChatOpen = false
    // R77 - manual join-with-code (web chats-tab.tsx:1383 kebab parity): the
    // entry sheet asks for the code, then the REAL JoinInviteSheet previews
    // and joins through /api/invite/[code] exactly like the deep-link path.
    @State private var joinCodeEntryOpen = false
    @State private var joinCode: JoinCodePayload?
    // R14 5-b - the spotlight actions block's check-in pending flag.
    @State private var spotlightCheckinPending = false
    // R77 - PEOPLE row tap: one in-flight DM open at a time.
    @State private var directMessageBusy = false

    var body: some View {
        NavigationStack(path: Binding(get: { path }, set: { next in
            if next.count != path.count { session.noteRoomNavigationIntent() }
            path = next
            #if DEBUG && targetEnvironment(simulator)
            PulseReferenceFixture.traceRoom(.stackWrite, depth: path.count)
            #endif
            // Section 14 item 1 - the back-stack persists as IDs only.
            persistPathSnapshot(next)
        })) {
            ZStack(alignment: .top) {
                PulseChatCanvas(.inbox).ignoresSafeArea()
                content
            }
            .safeAreaInset(edge: .top, spacing: 0) { topChrome }
            .environment(\.colorScheme, prefs.uiTheme.usesSeasonalChatChrome ? .dark : colorScheme)
            .fontDesign(.default)
            .navigationBarHidden(true)
            .navigationDestination(for: RoomRoute.self) { route in
                ChatRoomView(conversation: route.conversation, session: session, prefs: prefs,
                    jumpMessageId: route.jumpMessageId, readVisitID: route.entryID, onLeft: {
                        // A completed departure isn't a new navigation intent:
                        // don't invalidate another destination still resolving.
                        path = RoomRoute.retiring(route, from: path)
                        #if DEBUG && targetEnvironment(simulator)
                        PulseReferenceFixture.traceRoom(.retired, depth: path.count)
                        #endif
                    })
            }
            .sheet(item: $viewModel.sheet) { target in
                ChatActionSheet(
                    conversation: target.conversation,
                    session: session,
                    onChanged: { Task { await viewModel.refreshQuiet(session: session) } },
                )
            }
            // Wave 6 - the three real discovery surfaces (stub toasts retired).
            .sheet(isPresented: $viewModel.mentionsOpen) {
                MentionsView(session: session) { conversation, messageId in
                    openRoom(conversation, jumpMessageId: messageId)
                }
            }
            .sheet(isPresented: $viewModel.channelsOpen) {
                ChannelsView(session: session) { conversation in
                    openRoom(conversation)
                }
            }
            .sheet(isPresented: $viewModel.foldersManageOpen) {
                FoldersManageSheet(
                    session: session,
                    conversations: viewModel.activeRows.map(\.conv),
                    onChanged: {
                        Task { await viewModel.reloadFolders(session: session) }
                    },
                )
            }
            .fullScreenCover(isPresented: $storiesViewerPresent) {
                if let model = session.stories {
                    StoryViewerView(session: session, stories: model, startUserId: storiesViewerStart) {
                        storiesViewerPresent = false
                        Task { await viewModel.refreshQuiet(session: session) } // rings re-sync on close
                    }
                }
            }
            .fullScreenCover(isPresented: $composerPresent) {
                if let model = session.stories {
                    StoryComposerView(session: session, stories: model, onPublished: {
                        composerPresent = false
                        Task { await viewModel.refreshQuiet(session: session) }
                    }, onClose: { composerPresent = false })
                }
            }
            // R3-A item 9 - the calls page (web calls-page parity). A row tap
            // rides the EXISTING linked-room bridge: RootView's
            // pendingLinkedRoomId receiver fetches the detail and opens the
            // chat exactly like pulse://room (R2-D item 6 path, untouched).
            .sheet(isPresented: $callsOpen) {
                CallsHistoryView(session: session, onOpenConversation: { conversationId in
                    callsOpen = false
                    session.pendingLinkedRoomId = conversationId
                })
            }
            // R3-A item 10 - the real new-chat composer (the SAME sheet the
            // dock's compose button hosts); a created/picked room opens right
            // here on the chats tab.
            .sheet(isPresented: $newChatOpen) {
                NewChatSheet(session: session) { conversation in
                    newChatOpen = false
                    openRoom(conversation)
                }
            }
            // R77 - join-with-code entry (web chats-tab.tsx:1383-1400 copy):
            // ask for the code, then hand off to the REAL JoinInviteSheet.
            .sheet(isPresented: $joinCodeEntryOpen) {
                JoinCodeEntrySheet(onPreview: { code in
                    joinCodeEntryOpen = false
                    joinCode = JoinCodePayload(code: code)
                })
            }
            .sheet(item: $joinCode) { payload in
                JoinInviteSheet(session: session, code: payload.code) { conversation in
                    openRoom(conversation)
                }
            }
            .fullScreenCover(isPresented: $viewModel.archivedOpen) {
                ArchivedPageView(
                    session: session,
                    rows: viewModel.archivedRows,
                    loading: viewModel.phase == .loading && viewModel.summaries.isEmpty,
                    onPress: { row in openRoom(row.conv) },
                    onLongPress: { row in viewModel.sheet = SheetTarget(conversation: row.conv) },
                    onPin: { row in viewModel.togglePin(row.conv, session: session) },
                    onArchive: { row in viewModel.setArchived(row.conv, false, session: session) },
                    onBack: { viewModel.archivedOpen = false },
                )
            }
        }
        .onAppear { viewModel.start(session: session, prefs: prefs) }
        .onDisappear { viewModel.cancelSelfOpening(); viewModel.stop() }

        .onChange(of: session.sessionGeneration) { _, _ in
            viewModel.cancelSelfOpening()
            viewModel.searchTextChanged(viewModel.query, session: session)
        }
        // Section 14 item 1 - process-death restoration: once summaries are
        // loaded the saved ID back-stack rebuilds with FRESH models.
        .onChange(of: viewModel.summaries, initial: true) { _, _ in
            restorePathSnapshotIfNeeded()
        }
        .onChange(of: session.ready) { _, ready in
            if ready { viewModel.searchTextChanged(viewModel.query, session: session) }
        }
        .onChange(of: newChatOpen) { _, open in if open { viewModel.cancelSelfOpening() } }
        .onChange(of: callsOpen) { _, open in if open { viewModel.cancelSelfOpening() } }
        .onChange(of: isActive) { _, active in
            if active {
                viewModel.start(session: session, prefs: prefs)
            } else {
                viewModel.cancelSelfOpening()
                viewModel.stop()
            }
        }
        .onReceive(session.$searchRequestTick.dropFirst().removeDuplicates()) { _ in
            enterSearch()
        }
        .onReceive(session.$pendingOpenRoom) { pending in
            // Dock compose / More → Saved hand a conversation here. The
            // Published value also replays on re-subscription, so consume
            // immediately (nil re-fire is guarded). Wave 2 - a saved-library
            // "open original" rides the SAME path with a jump target.
            guard let conv = pending else { return }
            let jump = session.pendingJumpMessageId
            session.consumePendingOpenRoom()
            session.consumePendingJumpMessageId()
            openRoom(conv, jumpMessageId: jump)
        }
    }


    // MARK: Section 14 item 1 - durable ID-only back-stack

    private func persistPathSnapshot(_ next: [RoomRoute]) {
        guard let owner = PulsePrefs.settingsOwnerKey(for: prefs.viewer?.id, gateway: PulseEndpoints.gatewayURL) else { return }
        RoomPathSnapshot.write(
            next.map { RoomPathEntry(roomId: $0.conversation.id, jumpMessageId: $0.jumpMessageId) },
            owner: owner,
            defaults: .standard,
        )
    }

    private func restorePathSnapshotIfNeeded() {
        guard !pathRestorationConsumed, let viewer = prefs.viewer, path.isEmpty else { return }
        pathRestorationConsumed = true
        let owner = PulsePrefs.settingsOwnerKey(for: viewer.id, gateway: PulseEndpoints.gatewayURL) ?? viewer.id
        let saved = RoomPathSnapshot.read(owner: owner, defaults: .standard)
        guard !saved.isEmpty else { return }
        let byId = Dictionary(uniqueKeysWithValues: viewModel.summaries.map { ($0.id, $0) })
        let rebuilt = RoomPathSnapshot.restore(
            saved: saved,
            snapshotOwner: viewer.id,
            currentOwner: viewer.id,
            loadedRoomIds: Set(byId.keys),
        ).compactMap { entry -> RoomRoute? in
            guard let summary = byId[entry.roomId] else { return nil }
            return RoomRoute(conversation: summary, jumpMessageId: entry.jumpMessageId)
        }
        if !rebuilt.isEmpty {
            path = rebuilt
            session.noteRoomNavigationIntent()
        }
    }

    // ── actions ──────────────────────────────────────────────

    private func enterSearch() {
        if viewModel.selectMode { viewModel.exitSelect() }
        withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) {
            // R2-D ITEM 8 - entering search reloads the recents rail.
            viewModel.enterSearchMode()
        }
        viewModel.searchFocused = true
    }

    private func exitSearch() {
        viewModel.closeSearch()
    }

    private func openRoom(_ conv: WireConversationSummary, jumpMessageId: String? = nil) {
        session.noteRoomNavigationIntent()
        viewModel.cancelSelfOpening()
        // R2-D ITEM 8 - a room opened from search makes its query a recent
        // (web pushRecent on chat/message activation parity).
        viewModel.noteQueryUsed()
        path.append(RoomRoute(conversation: conv, jumpMessageId: jumpMessageId))
        #if DEBUG && targetEnvironment(simulator)
        PulseReferenceFixture.traceRoom(.pathAppend, depth: path.count)
        #endif
    }

    /// R77 - PEOPLE row action (web spotlight People parity): start/open the
    /// DM through the SAME creation path NewChatSheet uses - never a fake row.
    private func startDirectMessage(_ user: WireUser) {
        guard !directMessageBusy, let viewer = session.viewer else { return }
        PulseHaptics.tap()
        session.noteRoomNavigationIntent()
        let api = session.api, epoch = session.sessionGeneration
        let navigation = session.roomNavigationGeneration
        directMessageBusy = true
        Task { @MainActor in
            defer {
                directMessageBusy = false
                if session.sessionGeneration == epoch { session.noteInboxChanged() }
            }
            do {
                let conv = try await PulseConversationNavigation.create(viewerId: viewer.id,
                    memberIds: [user.id], isGroup: false) {
                    try await api.createConversation(memberIds: [user.id], isGroup: false, name: nil)
                }
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                openRoom(conv)
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch,
                      session.roomNavigationGeneration == navigation else { return }
                session.toasts.show(ChatsViewModel.describe(error))
            }
        }
    }

    // ── fixed top chrome (header · chips · stories · folders) ──

    @ViewBuilder
    private var topChrome: some View {
        VStack(spacing: 0) {
            if viewModel.searching {
                SearchHeaderBar(
                    query: $viewModel.query,
                    focused: $viewModel.searchFocused,
                    onClose: exitSearch,
                    onQueryChange: { viewModel.searchTextChanged($0, session: session) },
                )
                .transition(.move(edge: .top).combined(with: .opacity))
            } else {
                ChatsHeaderBar(
                    session: session,
                    prefs: prefs,
                    onGoProfile: onGoProfile,
                    onGoContacts: onGoContacts,
                    onMentions: { viewModel.mentionsOpen = true },
                    onChannels: { viewModel.channelsOpen = true },
                    onArchived: { viewModel.archivedOpen = true },
                    onOwnNotes: { viewModel.pressSelf(session: session) { openRoom($0) } },
                    onNewChat: { newChatOpen = true },
                    // R3-A item 9 - the phone menu item opens the real
                    // call-history page (Call is a dock tab now too).
                    onPhone: {
                        PulseHaptics.tap()
                        callsOpen = true
                    },
                    // The camera opens the actual story composer; New chat and
                    // the full story reader remain in the overflow.
                    onCamera: {
                        PulseHaptics.tap()
                        guard session.stories != nil else {
                            session.toasts.show("Pick who you are on this device first.")
                            return
                        }
                        composerPresent = true
                    },
                    onStories: {
                        PulseHaptics.tap()
                        onGoStories()
                    },
                    onNotifications: onGoNotifications,
                    onSaved: { onGoSaved() },
                    onSettings: { onGoSettings() },
                    onStartSearch: {
                        PulseHaptics.tap()
                        enterSearch()
                    },
                    // R77 - the kebab's manual join-with-code row opens the
                    // entry sheet owned by this tab.
                    onJoinWithCode: {
                        PulseHaptics.tap()
                        joinCodeEntryOpen = true
                    },
                )
                .transition(.move(edge: .top).combined(with: .opacity))
            }

            // With actual conversations the rails travel with the river. The
            // same affordances remain available in the loading/error/empty states.
            if !viewModel.searching && viewModel.rows.isEmpty { discoveryRails }
        }

    }

    private var discoveryRails: some View {
        VStack(alignment: .leading, spacing: 0) {
            StoriesRowView(
                viewer: session.viewer,
                groups: viewModel.storyGroups,
                // Wave 4: ring = viewer (seeded at the tapped author),
                // "+"/empty own cell = composer (web-defect D1 fixed).
                onPress: { startUserId in
                    PulseHaptics.tap()
                    guard session.stories != nil else {
                        session.toasts.show("Pick who you are on this device first.")
                        return
                    }
                    if let startUserId {
                        storiesViewerStart = startUserId
                        storiesViewerPresent = true
                    } else {
                        composerPresent = true
                    }
                },
            )
            InboxFilterRail(
                filter: prefs.chatsFilter,
                unreadTotal: viewModel.unreadTotal,
                folders: viewModel.folders,
                activeFolderId: viewModel.activeFolderId,
                counts: viewModel.folderCounts,
                onSelect: { filter in
                    PulseHaptics.tap()
                    prefs.setChatsFilter(filter)
                    if filter == .all { viewModel.selectFolder(nil) }
                },
                onSelectFolder: { id in
                    PulseHaptics.tap()
                    viewModel.selectFolder(id)
                },
                onManage: {
                    PulseHaptics.tap()
                    viewModel.foldersManageOpen = true
                },
            )
        }
    }

    // ── scroll area states (priority order per spec §7) ──────

    @ViewBuilder
    private var content: some View {
        ZStack {
            if viewModel.searching {
                searchResults
            } else if viewModel.phase == .loading && viewModel.summaries.isEmpty {
                ChatsSkeletonView()
            } else if viewModel.rows.isEmpty {
                if case .failed(let message) = viewModel.phase {
                    ErrorCard(message: message) {
                        Task { await viewModel.refresh(session: session, force: true) }
                    }
                } else {
                    EmptyChatsCard(onSayHi: onGoContacts)
                }
            } else {
                mainList
            }

            if viewModel.selectMode {
                // Pinned near the bottom, centered (web §7.5: bottom-[86px]) -
                // the outer ZStack is top-aligned, so pin via a filling spacer.
                VStack {
                    Spacer(minLength: 0)
                    MultiSelectBar(
                        count: viewModel.selection.count,
                        archivePending: viewModel.batchArchivePending,
                        mutePending: viewModel.batchMutePending,
                        readPending: viewModel.batchReadPending,
                        onArchive: { viewModel.batchArchive(session: session) },
                        onMute: { viewModel.batchMute8h(session: session) },
                        onRead: { viewModel.batchMarkRead(session: session) },
                        onExit: { viewModel.exitSelect() },
                    )
                    .padding(.bottom, 86)
                }
                .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
        .animation(.pulse(.pulseSnappy, reduceMotion: reduceMotion), value: viewModel.selectMode)
    }

    private var mainList: some View {
        ScrollView {
            LazyVStack(spacing: 0) {
                discoveryRails
                rowsBlock
                    .id(viewModel.entranceGeneration)

                if viewModel.visibleRows.isEmpty && !viewModel.activeRows.isEmpty {
                    inboxEmptyNotice(filterEmptyCopy)
                }
                if viewModel.activeRows.isEmpty && !viewModel.archivedRows.isEmpty {
                    inboxEmptyNotice("Every chat is archived.\nNew messages bring chats back here.")
                }

                // Last conversation must clear the floating dock when scrolled to the end.
                Color.clear.frame(height: ChatMeasure.dock + 18).accessibilityHidden(true)
            }
        }
        .scrollDismissesKeyboard(.immediately)
        .refreshable { await viewModel.refresh(session: session, force: true) }
    }

    @ViewBuilder
    private var rowsBlock: some View {
        // Pin ordering remains functional, but a second pair of section labels no longer
        // consumes two conversation rows on a small phone. Each pinned row has its own mark.
        let ordered = viewModel.visibleRows.filter { $0.isPinned } + viewModel.visibleRows.filter { !$0.isPinned }
        ForEach(Array(ordered.enumerated()), id: \.element.id) { index, row in
            rowView(row, entranceIndex: viewModel.entranceOn ? index : nil)
        }
        .transition(reduceMotion ? .opacity : AnyTransition.folderReplay)
    }

    private func rowView(_ row: ChatRowModel, entranceIndex: Int?) -> some View {
        ConversationRow(
            row: row,
            viewerId: session.viewer?.id ?? "",
            archivedContext: false,
            entranceIndex: entranceIndex,
            selectMode: viewModel.selectMode,
            selected: viewModel.selection.contains(row.id),
            onPress: {
                #if DEBUG && targetEnvironment(simulator)
                PulseReferenceFixture.traceRoom(viewModel.selectMode ? .buttonSelect : .buttonOpen, depth: path.count)
                #endif
                if viewModel.selectMode {
                    viewModel.toggleSelect(row.id)
                } else {
                    openRoom(row.conv)
                }
            },
            onLongPress: {
                #if DEBUG && targetEnvironment(simulator)
                PulseReferenceFixture.traceRoom(.longPress, depth: path.count)
                #endif
                viewModel.enterSelect(row.id)
            },
            onPin: { viewModel.togglePin(row.conv, session: session) },
            onArchive: { viewModel.setArchived(row.conv, !row.isArchived, session: session) },
        )
    }

    private func inboxEmptyNotice(_ detail: String) -> some View {
        Text(detail)
            .font(.footnote)
            .foregroundStyle(PulseTheme.emberLabelInk(fallback: PulseTheme.textTertiary))
            .multilineTextAlignment(.center)
            .frame(maxWidth: .infinity)
            .modifier(PulseBotanicalPanelChrome())
            .padding(.horizontal, 16)
            .padding(.vertical, 18)
    }

    private var filterEmptyCopy: String {
        if viewModel.activeFolderId != nil {
            return "This folder is empty - tap the folder button on the rail to add chats."
        }
        switch prefs.chatsFilter {
        case .unread: return "No unread chats - you are all caught up."
        case .groups: return "No groups yet - start one from Contacts."
        default: return "Nothing here yet."
        }
    }

    // ── Inbox search: local matches remain useful while signed history loads ──

    @Environment(\.pulseBotanicalTheme) private var spotlightTheme
    @State private var openingSearchMessage: (id: String, ticket: UUID)?
    private var spotlightSeasonal: Bool { spotlightTheme.usesSeasonalChatChrome }
    private var spotlightAccent: Color { spotlightSeasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent }
    private var spotlightInk: Color { spotlightSeasonal ? PulseTheme.emberText : PulseSoftSurface.ink }
    private var spotlightQuiet: Color { spotlightSeasonal ? PulseTheme.emberText.opacity(0.77) : PulseSoftSurface.quiet }
    private var spotlightPanel: Color { spotlightSeasonal ? PulseTheme.emberChrome : PulseSoftSurface.panel }
    private var spotlightTerm: String { InboxMessageSearchPresentation.term(viewModel.query) }
    private var spotlightIsDark: Bool {
        prefs.appearance == "dark" || (prefs.appearance == "system" && colorScheme == .dark)
    }

    private var messageSearchPresentation: InboxMessageSearchPresentation {
        .init(live: viewModel.query, requested: viewModel.deferredQuery,
              isSearching: viewModel.serverSearching, error: viewModel.searchError,
              visibleCount: viewModel.serverHits?.count, hasOlder: viewModel.searchHasOlder, hasNewer: viewModel.searchHasNewer)
    }

    private func spotlightPanelRows<Items: View>(@ViewBuilder _ items: () -> Items) -> some View {
        LazyVStack(alignment: .leading, spacing: 1, content: items)
            .padding(.horizontal, 8)
            .padding(.vertical, 5)
            .background(spotlightPanel, in: RoundedRectangle(cornerRadius: 17, style: .continuous))
    }

    private func spotlightHeading(_ text: String, count: Int? = nil) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 6) {
            Text(text).font(.headline).foregroundStyle(spotlightInk)
                .accessibilityAddTraits(.isHeader)
            if let count {
                Text(count.formatted()).font(.caption.monospacedDigit()).foregroundStyle(spotlightQuiet)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 2)
    }

    private func spotlightActionRow(_ title: String, icon: ChatInk, detail: String? = nil,
                                    action: @escaping () -> Void) -> some View {
        Button {
            PulseHaptics.tap()
            action()
        } label: {
            ChatMetadataRow(title: title, glyph: icon, detail: detail)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(title)
        .accessibilityHint(Text(detail ?? ""))
    }

    /// Existing Hub shortcut; its mutation and response handling are not part of search.
    private func runSpotlightCheckin() {
        guard !spotlightCheckinPending else { return }
        spotlightCheckinPending = true
        Task {
            defer { spotlightCheckinPending = false }
            do {
                let result = try await session.api.checkinWallet()
                let streak = result.streak ?? 1
                session.particles.fire(kind: .confetti, count: 60)
                PulseHaptics.success()
                session.toasts.show("Checked in - +\(result.reward ?? 25) PC" + (streak > 1 ? " · \(streak)-day streak" : ""))
            } catch {
                session.toasts.show((error as? PulseAPIClient.Failure)?.message ?? "Check-in failed")
            }
        }
    }

    private var searchResults: some View {
        ScrollView {
            LazyVStack(alignment: .leading, spacing: 11) {
                if spotlightTerm.isEmpty {
                    spotlightIntro
                    if !viewModel.spotlightRecents.isEmpty { spotlightRecentSearches }
                    spotlightHeading("Shortcuts")
                    spotlightPanelRows {
                        spotlightActionRow("New chat", icon: .message, detail: "Pick someone to message") { newChatOpen = true }
                        spotlightActionRow(spotlightCheckinPending ? "Checking in…" : "Check in to Hub", icon: .explore,
                            detail: "Daily Pulse Coins reward", action: runSpotlightCheckin)
                            .disabled(spotlightCheckinPending)
                        spotlightActionRow(spotlightIsDark ? "Switch to light theme" : "Switch to dark theme",
                            icon: .settings, detail: "Appearance") {
                            prefs.setAppearance(spotlightIsDark ? "light" : "dark")
                        }
                    }
                }
                spotlightChats
                if !spotlightTerm.isEmpty {
                    spotlightPeople
                    spotlightMessageResults
                }
            }
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.top, 8)
            .padding(.bottom, 28)
        }
        .scrollDismissesKeyboard(.interactively)
        .accessibilityIdentifier("native-inbox-search-results")
        .onChange(of: viewModel.query) { _, _ in openingSearchMessage = nil }
        .onChange(of: viewModel.serverSearching) { _, searching in
            if searching { openingSearchMessage = nil }
        }
        .onDisappear { openingSearchMessage = nil }
    }

    private var spotlightIntro: some View {
        HStack(alignment: .top, spacing: 10) {
            ChatInk.search.glyph(20).foregroundStyle(spotlightAccent)
                .frame(width: 36, height: 36)
                .background(spotlightAccent.opacity(0.12), in: RoundedRectangle(cornerRadius: 12))
            VStack(alignment: .leading, spacing: 3) {
                Text("Find a chat, person or message").font(.headline).foregroundStyle(spotlightInk)
                    .accessibilityAddTraits(.isHeader)
                Text("Enter two or more characters to search message history.")
                    .font(.footnote).foregroundStyle(spotlightQuiet)
            }
            .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(12)
        .background(spotlightPanel, in: RoundedRectangle(cornerRadius: 17, style: .continuous))
    }

    private var spotlightRecentSearches: some View {
        VStack(alignment: .leading, spacing: 5) {
            spotlightHeading("Recent searches")
            spotlightPanelRows {
                ForEach(viewModel.spotlightRecents, id: \.self) { recent in
                    spotlightActionRow(recent, icon: .pending) {
                        viewModel.searchTextChanged(recent, session: session)
                    }
                    .accessibilityHint("Runs this recent search")
                }
                Button(role: .destructive) {
                    PulseHaptics.tap()
                    viewModel.clearSpotlightRecents()
                } label: {
                    ChatMetadataRow(title: "Clear recent searches", glyph: .trash, chevron: false)
                }
                .buttonStyle(.plain)
            }
        }
    }

    @ViewBuilder private var spotlightChats: some View {
        let matches = viewModel.filteredRows
        if !matches.isEmpty {
            spotlightHeading(spotlightTerm.isEmpty ? "Your chats" : "Chats", count: matches.count)
            if viewModel.summaries.isEmpty && !viewModel.cachedRows.isEmpty {
                Text("From your saved inbox").font(.footnote).foregroundStyle(spotlightQuiet)
            }
            spotlightPanelRows {
                ForEach(matches) { row in
                    ConversationRow(
                        row: row,
                        viewerId: session.viewer?.id ?? "",
                        archivedContext: false,
                        entranceIndex: nil,
                        selectMode: false,
                        selected: false,
                        onPress: { openRoom(row.conv) },
                        onLongPress: { viewModel.sheet = SheetTarget(conversation: row.conv) },
                        onPin: { viewModel.togglePin(row.conv, session: session) },
                        onArchive: { viewModel.setArchived(row.conv, !row.isArchived, session: session) }
                    )
                }
            }
        } else if !spotlightTerm.isEmpty {
            spotlightStatus(title: "Chats", detail: localChatSearchAvailability, mark: .message)
        }
    }

    private var localChatSearchAvailability: String {
        if !viewModel.cachedRows.isEmpty || !viewModel.summaries.isEmpty { return "No matches in loaded chats." }
        switch viewModel.phase {
        case .idle, .loading: return "Chats aren’t loaded yet."
        case .failed: return "Chats aren’t available right now."
        case .loaded: return "No matches in loaded chats."
        }
    }

    @ViewBuilder private var spotlightPeople: some View {
        let matches = viewModel.peopleMatches
        if !matches.isEmpty {
            spotlightHeading("People", count: matches.count)
            if directMessageBusy { spotlightStatus(title: "Opening chat…", detail: nil, mark: .pending, busy: true) }
            spotlightPanelRows {
                ForEach(matches) { user in
                    Button { startDirectMessage(user) } label: {
                        HStack(spacing: 9) {
                            RowAvatar(name: user.name, colorName: user.color, photoPath: user.avatar, size: 38, personID: user.id)
                                .accessibilityHidden(true)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(user.name).font(.subheadline.weight(.semibold)).foregroundStyle(spotlightInk)
                                if let handle = user.username, !handle.isEmpty {
                                    Text("@\(handle)").font(.footnote).foregroundStyle(spotlightQuiet)
                                }
                            }
                            .fixedSize(horizontal: false, vertical: true)
                            Spacer(minLength: 6)
                            ChatInk.chevronRight.glyph(13).foregroundStyle(spotlightQuiet)
                        }
                        .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
                        .padding(.vertical, 3)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .disabled(directMessageBusy)
                    .accessibilityLabel("Message \(user.name)")
                    .accessibilityValue(user.username.flatMap { $0.isEmpty ? nil : "@" + $0 } ?? "")
                }
            }
        } else if viewModel.directoryUsers == nil {
            spotlightStatus(title: "People", detail: "People results aren’t loaded.", mark: .account)
        }
    }

    @ViewBuilder private var spotlightMessageResults: some View {
        let presentation = messageSearchPresentation
        let hits = viewModel.serverHits ?? []
        switch presentation {
        case .idle:
            EmptyView()
        case .shortQuery:
            spotlightStatus(title: "Messages", detail: "Enter at least two characters to search message history.", mark: .search)
        case .searching:
            spotlightStatus(title: "Searching messages…", detail: nil, mark: .pending, busy: true)
        case .failure(let error):
            PulseRecoveryNotice(message: error, actionLabel: "Retry message search", onAction: {
                viewModel.searchTextChanged(viewModel.query, session: session, resetPage: false)
            })
        case .unavailable:
            PulseRecoveryNotice(message: "Message search isn’t available right now.", actionLabel: "Retry message search", onAction: {
                viewModel.searchTextChanged(viewModel.query, session: session)
            })
        case .empty(let hasPage):
            spotlightStatus(title: "Messages",
                detail: hasPage ? "No visible matching messages on this page." : "No visible messages match this search.",
                mark: .search)
        case .matches:
            spotlightHeading("Messages", count: hits.count)
            spotlightPanelRows {
                ForEach(hits, id: \.id) { hit in
                    SearchMessageRowView(hit: hit, query: spotlightTerm,
                        isOpening: openingSearchMessage?.id == hit.id) { openSearchMessage(hit) }
                        .disabled(openingSearchMessage != nil)
                }
            }
        }
        if spotlightTerm == viewModel.deferredQuery && (viewModel.searchHasNewer || viewModel.searchHasOlder) {
            ChatSheetActionRail {
                if viewModel.searchHasNewer {
                    Button { searchMessagePage(older: false) } label: {
                        ChatSheetActionLabel(title: "Newer results")
                    }
                }
                if viewModel.searchHasOlder {
                    Button { searchMessagePage(older: true) } label: {
                        ChatSheetActionLabel(title: "Search older history", mark: .pending)
                    }
                }
            }
            .buttonStyle(.plain)
            .disabled(viewModel.serverSearching)
        }
    }

    private func spotlightStatus(title: String, detail: String?, mark: ChatInk, busy: Bool = false) -> some View {
        HStack(alignment: .top, spacing: 9) {
            if busy { ProgressView().tint(spotlightAccent).controlSize(.small).accessibilityHidden(true) }
            else { mark.glyph(17).foregroundStyle(spotlightAccent) }
            VStack(alignment: .leading, spacing: 3) {
                Text(title).font(.subheadline.weight(.semibold)).foregroundStyle(spotlightInk)
                if let detail { Text(detail).font(.footnote).foregroundStyle(spotlightQuiet) }
            }
            .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(11)
        .background(spotlightPanel, in: RoundedRectangle(cornerRadius: 15, style: .continuous))
        .accessibilityElement(children: .combine)
    }

    private func searchMessagePage(older: Bool) {
        openingSearchMessage = nil
        viewModel.searchPage(older: older, session: session)
    }

    private func openSearchMessage(_ hit: WireSearchMessage) {
        let epoch = session.sessionGeneration, api = session.api, store = session.store
        func hasExactHit() -> Bool {
            viewModel.serverHits?.contains(where: { $0.id == hit.id && $0.conversationId == hit.conversationId }) == true
        }
        guard openingSearchMessage == nil, viewModel.searching,
              spotlightTerm == viewModel.deferredQuery, hit.isVisibleSearchHit(), let viewer = session.viewer,
              session.ownsSignedRoomRead(api, generation: epoch, store: store), hasExactHit() else { return }
        if let cached = viewModel.summaries.first(where: { $0.id == hit.conversationId }) {
            openRoom(cached, jumpMessageId: hit.id)
            return
        }
        let ticket = UUID(), navigation = session.roomNavigationGeneration, term = spotlightTerm
        openingSearchMessage = (hit.id, ticket)
        Task { @MainActor in
            defer { if openingSearchMessage?.ticket == ticket { openingSearchMessage = nil } }
            @MainActor func isCurrent() -> Bool {
                !Task.isCancelled && openingSearchMessage?.ticket == ticket && viewModel.searching &&
                    session.ownsSignedRoomRead(api, generation: epoch, store: store) &&
                    session.roomNavigationGeneration == navigation && spotlightTerm == term &&
                    viewModel.deferredQuery == term && hit.isVisibleSearchHit() && hasExactHit()
            }
            do {
                let conv = try await api.conversationDetail(id: hit.conversationId, userId: viewer.id)
                guard isCurrent() else { return }
                guard conv.id == hit.conversationId else {
                    session.toasts.show("Couldn’t verify this result’s chat. Search again to retry.")
                    return
                }
                openRoom(conv, jumpMessageId: hit.id)
            } catch {
                guard isCurrent() else { return }
                session.toasts.show("Couldn’t open this result. Check your connection or try again.")
            }
        }
    }

}

// ─────────────────────────────────────────────────────────────
// Header bars
// ─────────────────────────────────────────────────────────────

private struct ChatsHeaderBar: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    let onGoProfile: () -> Void
    let onGoContacts: () -> Void
    let onMentions: () -> Void
    let onChannels: () -> Void
    let onArchived: () -> Void
    let onOwnNotes: () -> Void
    let onNewChat: () -> Void
    let onPhone: () -> Void
    let onCamera: () -> Void
    let onStories: () -> Void
    let onNotifications: () -> Void
    let onSaved: () -> Void
    let onSettings: () -> Void
    let onStartSearch: () -> Void
    /// R77 - opens the manual join-with-code entry sheet.
    var onJoinWithCode: () -> Void = {}

    @ScaledMetric(relativeTo: .title2) private var titleSize: CGFloat = 27
    var body: some View {
        VStack(spacing: 0) {
            // PULSE EMBER header (EMB-I): large white title left, glass
            // Circle cluster right: search, notifications and more actions.
            HStack(spacing: 4) {
                Text("Chats")
                    .accessibilityAddTraits(.isHeader)
                    .font(.system(size: titleSize, weight: .semibold))
                    .tracking(-0.75)
                    .foregroundStyle(PulseSoftSurface.ink)
                    .frame(maxWidth: .infinity, alignment: .leading)

                Button(action: onStartSearch) { ChatInk.search.medallion() }
                    .buttonStyle(.plain).accessibilityLabel("Start searching")
                    .accessibilityIdentifier("native-inbox-search-open")
                Button(action: onCamera) { ChatInk.camera.medallion() }
                    .buttonStyle(.plain).accessibilityLabel("Create a story")

                Menu {
                    Section("Inbox") {
                        Button("Note to self", systemImage: "note.text", action: onOwnNotes)
                        Button("Mentions", systemImage: "at", action: onMentions)
                        Button("Channels", systemImage: "dot.radiowaves.left.and.right", action: onChannels)
                        Button("Archived", systemImage: "archivebox", action: onArchived)
                    }
                    Button {
                        PulseHaptics.tap()
                        onNewChat()
                    } label: {
                        Label("New chat", systemImage: "square.and.pencil")
                    }
                    Button {
                        PulseHaptics.tap()
                        onNotifications()
                    } label: {
                        let count = session.incomingSparkCount
                        Label(count == 0 ? "Notifications" : "Notifications (\(count))", systemImage: "bell")
                    }
                    Button {
                        PulseHaptics.tap()
                        onGoContacts()
                    } label: {
                        Label("Contacts", systemImage: "person.2")
                    }
                    Button {
                        PulseHaptics.tap()
                        onJoinWithCode()
                    } label: {
                        Label("Join with code", systemImage: "link.badge.plus")
                    }
                    Button {
                        PulseHaptics.tap()
                        onGoProfile()
                    } label: {
                        Label("Open my profile", systemImage: "person")
                    }
                    Button {
                        PulseHaptics.tap()
                        onPhone()
                    } label: {
                        Label("Calls", systemImage: "phone")
                    }
                    Button {
                        PulseHaptics.tap()
                        onSaved()
                    } label: {
                        Label("Saved", systemImage: "bookmark")
                    }
                    Button {
                        PulseHaptics.tap()
                        onStories()
                    } label: {
                        Label("Stories", systemImage: "sparkles")
                    }
                    Button {
                        PulseHaptics.tap()
                        onSettings()
                    } label: {
                        Label("Settings", systemImage: "gearshape")
                    }
                    Button {
                        PulseHaptics.tap()
                        prefs.cycleAppearance()
                    } label: {
                        Label("Appearance: \(appearanceName)", systemImage: appearanceIcon)
                    }
                } label: {
                    ChatInk.more.medallion()
                        .overlay(alignment: .topTrailing) {
                            if session.incomingSparkCount > 0 {
                                Circle().fill(PulseTheme.emberRed).frame(width: 7, height: 7).padding(5)
                            }
                        }
                }
                .accessibilityLabel("More options")
            }
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.top, 12)
            .padding(.bottom, 5)

        }
    }

    private var appearanceIcon: String {
        switch prefs.appearance {
        case "light": return "sun.max.fill"
        case "dark": return "moon.fill"
        default: return "circle.lefthalf.filled"
        }
    }

    private var appearanceName: String {
        switch prefs.appearance {
        case "light": return "Light"
        case "dark": return "Dark"
        default: return "System"
        }
    }
}

private extension PulseTheme {
    /// 6pt title dot - emerald 400→600.
    static var emeraldGradient: LinearGradient {
        LinearGradient(colors: [emerald400, emerald600], startPoint: .topLeading, endPoint: .bottomTrailing)
    }
}

/// One native editor throughout a search. Clear edits the draft; Cancel exits.
/// The field keeps its authored seasonal material and expands with Dynamic Type.
private struct SearchHeaderBar: View {
    @Binding var query: String
    @Binding var focused: Bool
    // .focused() requires a FocusState projection, not a plain Binding -
    // keep the view-local FocusState and mirror it both ways with the
    // parent-owned binding (pill tap sets searchFocused = true → keyboard).
    @FocusState private var keyFocus: Bool
    let onClose: () -> Void
    let onQueryChange: (String) -> Void

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var systemContrast
    private var seasonal: Bool { theme.usesSeasonalChatChrome }
    private var ink: Color { seasonal ? PulseTheme.emberText : PulseSoftSurface.ink }
    private var quietInk: Color { seasonal ? PulseTheme.emberDim : PulseSoftSurface.quiet }
    private var actionInk: Color { seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent }
    private var strong: Bool { raised || systemContrast == .increased }
    private var still: Bool { reduceMotion || PulseMotion.reduceMotion }

    var body: some View {
        HStack(spacing: 8) {
            HStack(spacing: 10) {
                if !textSize.isAccessibilitySize {
                    ChatInk.search.glyph(16).foregroundStyle(quietInk)
                }
                TextField(
                    "Search chats and messages",
                    text: Binding(
                        get: { query },
                        set: { onQueryChange($0) },
                    ),
                )
                .font(.subheadline)
                .foregroundStyle(ink)
                .tint(actionInk)
                .autocorrectionDisabled()
                .textInputAutocapitalization(.never)
                .focused($keyFocus)
                .onAppear { if focused { keyFocus = true } }
                .onChange(of: keyFocus) { focused = $0 }
                .onChange(of: focused) { keyFocus = $0 }
                .accessibilityLabel("Search chats and messages")
                .accessibilityIdentifier("native-inbox-search-editor")

                if !query.isEmpty {
                    Button {
                        onQueryChange("")
                        keyFocus = true
                    } label: {
                        ChatInk.close.glyph(13).foregroundStyle(quietInk)
                            .frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("Clear search")
                    .accessibilityIdentifier("native-inbox-search-clear")
                    .transition(still ? .identity : .opacity)
                }
            }
            .padding(.leading, 16)
            .padding(.trailing, 10)
            .frame(minHeight: 44)
            .frame(maxWidth: .infinity)
            .background {
                let shape = RoundedRectangle(cornerRadius: 16, style: .continuous)
                if seasonal { shape.fill(PulseTheme.seasonalSurfaceMaterial()) }
                else { shape.fill(PulseSoftSurface.panel) }
            }
            .overlay {
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .strokeBorder(focused || strong ? actionInk.opacity(strong ? 0.85 : 0.58)
                                    : (seasonal ? PulseTheme.hairlineStrong : PulseSoftSurface.stroke))
                    .allowsHitTesting(false)
            }
            .animation(still ? nil : .easeOut(duration: 0.13), value: focused)
            .animation(still ? nil : .easeOut(duration: 0.13), value: query.isEmpty)

            Button(action: onClose) {
                Group {
                    if textSize.isAccessibilitySize { ChatInk.back.glyph(17) }
                    else { Text("Cancel").font(.subheadline.weight(.medium)) }
                }
                .foregroundStyle(actionInk)
                .frame(minWidth: 44, minHeight: 44)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Cancel search")
            .accessibilityIdentifier("native-inbox-search-cancel")
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 10)
    }
}

// ─────────────────────────────────────────────────────────────
// Filter chips · stories · folders
// ─────────────────────────────────────────────────────────────

private enum ChatRailInk {
    static var seasonal: Bool { PulseTheme.activeUiTheme.usesSeasonalChatChrome }
    static var selectedInk: Color { seasonal ? PulseTheme.emberChrome : PulseSoftSurface.accent }
    static var selectionFill: Color { seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.selected }
    static var quietInk: Color { seasonal ? PulseTheme.emberText.opacity(0.86) : PulseSoftSurface.quiet }
    static var quietFill: Color { .clear }
}

private struct InboxFilterRail: View {
    let filter: PulsePrefs.ChatsFilter
    let unreadTotal: Int
    let folders: [WireFolder]?
    let activeFolderId: String?
    let counts: [String: Int]
    let onSelect: (PulsePrefs.ChatsFilter) -> Void
    let onSelectFolder: (String?) -> Void
    let onManage: () -> Void

    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                chip(.all, "All")
                chip(.unread, "Unread")
                chip(.groups, "Groups")
                ForEach(folders ?? [], id: \.id) { folder in
                    railPill(
                        id: folder.id,
                        icon: PulseFolderIconId.normalize(folder.emoji).symbolName,
                        label: folder.name,
                        count: counts[folder.id] ?? 0,
                    )
                }
                Button(action: onManage) {
                    ChatInk.settings.medallion(ink: 16, diameter: 32)
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Manage chat folders")
            }
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.vertical, 6)
        }
    }

    private func chip(_ key: PulsePrefs.ChatsFilter, _ label: String) -> some View {
        let active = filter == key && (key != .all || activeFolderId == nil)
        return Button {
            onSelect(key)
        } label: {
            HStack(spacing: 4) {
                if key == .unread && unreadTotal > 0 && !active {
                    Text(unreadTotal > 99 ? "99+" : "\(unreadTotal)")
                        .font(.caption2.weight(.bold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 4)
                        .frame(minWidth: 15, minHeight: 15)
                        .background(Capsule().fill(PulseTheme.emberRed))
                        .accessibilityHidden(true)
                }
                Text(label)
            }
            .font(.footnote.weight(.semibold))
            .foregroundStyle(active ? ChatRailInk.selectedInk : ChatRailInk.quietInk)
            .padding(.horizontal, ChatMeasure.gutter)
            .padding(.vertical, 5)
            .frame(minHeight: 31)
            .contentShape(Capsule())
            .background(
                RoundedRectangle(cornerRadius: 11).fill(active ? ChatRailInk.selectionFill : ChatRailInk.quietFill),
            )
            .frame(minHeight: 44).contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("\(label) filter")
        .accessibilityValue(key == .unread && unreadTotal > 0 ? "\(unreadTotal) unread chats" : "")
        .accessibilityAddTraits(active ? .isSelected : [])
    }

    // R18 icon-id contract - the folder glyph is the registry SF Symbol for
    // the stored icon id (stale values normalize to the default).
    private func railPill(id: String, icon: String, label: String, count: Int) -> some View {
        let active = activeFolderId == id
        return Button {
            onSelectFolder(active ? nil : id)
        } label: {
            HStack(spacing: 6) {
                Image(systemName: icon)
                    .font(.system(size: 12, weight: .medium))
                Text(label)
                    .lineLimit(1)
                    .frame(maxWidth: 96, alignment: .leading)
                if count > 0 {
                    Text(count > 99 ? "99+" : "\(count)")
                        .font(.system(size: 9, weight: .bold))
                        .foregroundStyle(active ? ChatRailInk.selectedInk : .white)
                        .padding(.horizontal, 4)
                        .frame(minWidth: 15, minHeight: 15)
                        .background(
                            Capsule().fill(active ? Color.black.opacity(0.18) : PulseTheme.emberRed),
                        )
                }
            }
            .font(.system(size: 13, weight: .semibold))
            .foregroundStyle(active ? ChatRailInk.selectedInk : ChatRailInk.quietInk)
            .padding(.horizontal, 11)
            .frame(minHeight: 31)
            .background(
                RoundedRectangle(cornerRadius: 11).fill(active ? ChatRailInk.selectionFill : ChatRailInk.quietFill),
            )
            .frame(minHeight: 44).contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("Folder \(label)")
        .accessibilityAddTraits(active ? .isSelected : [])
    }
}

private struct StoriesRowView: View {
    let viewer: PulseViewer?
    let groups: [WireStoryGroup]
    /// arg = author userId to seed the viewer, nil = open the composer (own cell without a live story)
    let onPress: (String?) -> Void

    var body: some View {
        VStack(spacing: 0) {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 9) {
                    StoryRingCell(
                        name: viewer?.name ?? "You",
                        color: viewer?.color,
                        ring: myStoryGroup != nil ? .unseen : .none,
                        plus: true, // D1: "+" stays reachable even while a story is live
                        label: "You",
                        onPress: {
                            onPress(myStoryGroup?.user?.id) // live → viewer; none → composer
                        },
                        photoPath: viewer?.avatar,
                        thumbnailPath: myStoryGroup.flatMap(latestImageStory),
                        compact: true,
                    )
                    ForEach(otherGroups, id: \.user?.id) { group in
                        if let user = group.user {
                            StoryRingCell(
                                name: user.name,
                                color: user.color,
                                ring: group.allSeen == true ? .seen : .unseen,
                                plus: false,
                                label: user.name,
                                onPress: { onPress(user.id) },
                                photoPath: user.avatar,
                                thumbnailPath: latestImageStory(group),
                                compact: true,
                                storyCount: group.stories?.filter { PulseRemediationLogic.isAlive($0.expiresAt) }.count ?? 0,
                            )
                        }
                    }
                }
                .padding(.horizontal, ChatMeasure.gutter)
                .padding(.top, 9)
                .padding(.bottom, 5)
            }
        }
    }

    // EMB-I - newest image-story path for the card fill (existing wire
    // shape only, no new endpoint): the first image story in the group.
    private func latestImageStory(_ group: WireStoryGroup) -> String? {
        group.stories?.first(where: { $0.imagePath != nil })?.imagePath
    }

    // R1-W2G - the ring partition lives in PulseStoryRing (StoryEngine.swift),
    // pinned by PulseStoryChannelTests.
    private var myStoryGroup: WireStoryGroup? {
        PulseStoryRing.mine(groups)
    }

    private var otherGroups: [WireStoryGroup] {
        PulseStoryRing.others(groups)
    }
}

// ─────────────────────────────────────────────────────────────
// Cards & pills
// ─────────────────────────────────────────────────────────────

/// Note to Self hero card - deep glass, glyph tile, Create/Open chip.
private struct NoteToSelfCard: View {
    let exists: Bool
    let creating: Bool
    let onPress: () -> Void

    var body: some View {
        Button(action: onPress) {
            HStack(spacing: 12) {
                ZStack {
                    RoundedRectangle(cornerRadius: 12, style: .continuous)
                        .fill(PulseTheme.emberSignalGradient)
                    Image(systemName: "book.closed.fill")
                        .font(.system(size: 16, weight: .semibold))
                        .foregroundStyle(.white)
                    // Top radial highlight (web glass-sheen on the tile).
                    RadialGradient(
                        colors: [Color.white.opacity(0.55), .clear],
                        center: UnitPoint(x: 0.5, y: 0.0),
                        startRadius: 0, endRadius: 26,
                    )
                    .clipShape(RoundedRectangle(cornerRadius: 12, style: .continuous))
                }
                .frame(width: 36, height: 36)
                .shadow(color: PulseTheme.emberGlowBottom.opacity(0.30), radius: 3, y: 1)

                VStack(alignment: .leading, spacing: 2) {
                    Text("Note to Self")
                        .font(.system(size: 14, weight: .semibold))
                        .tracking(-0.2)
                        .foregroundStyle(.white)
                    Text("Your private space - notes, links, ideas")
                        .font(.system(size: 11.5))
                        .foregroundStyle(Color.white.opacity(0.55))
                }
                .frame(maxWidth: .infinity, alignment: .leading)

                if creating {
                    ProgressView()
                        .controlSize(.small)
                        .tint(.white)
                } else if exists {
                    HStack(spacing: 1) {
                        Text("Open")
                        Image(systemName: "chevron.right")
                    }
                    .font(.system(size: 11, weight: .bold))
                    .foregroundStyle(PulseTheme.emberGlowTop)
                } else {
                    HStack(spacing: 1) {
                        Text("Create")
                        Image(systemName: "chevron.right")
                    }
                    .font(.system(size: 11, weight: .bold))
                    .foregroundStyle(.white)
                    .padding(.init(top: 4, leading: 8, bottom: 4, trailing: 5))
                    .background(Capsule().fill(PulseTheme.emberGlowBottom))
                    .shadow(color: PulseTheme.emberGlowBottom.opacity(0.30), radius: 3, y: 1)
                }
            }
            .padding(.horizontal, 12)
            .padding(.vertical, 10)
            .background(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .fill(Color.white.opacity(0.05)),
            )
            .overlay(
                RoundedRectangle(cornerRadius: 16, style: .continuous)
                    .strokeBorder(Color.white.opacity(0.10), lineWidth: 1),
            )
        }
        .buttonStyle(PulseButtonStyle())
        .padding(.horizontal, 8)
        .padding(.top, 4)
        .padding(.bottom, 4)
        .accessibilityLabel(exists ? "Open Note to Self - your private space" : "Create Note to Self - your private space")
    }
}

/// Mentions / Channels / Archived entry pill - glass, h-11.
private struct EntryPill: View {
    let icon: String
    let title: String
    let trailing: String
    let badgeCount: Int
    let onPress: () -> Void

    var body: some View {
        Button(action: onPress) {
            HStack(spacing: 10) {
                Image(systemName: icon)
                    .font(.system(size: 16, weight: .medium))
                    .foregroundStyle(Color.white.opacity(0.80))
                Text(title)
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(.white)
                if badgeCount > 0 {
                    Text(badgeCount > 99 ? "99+" : "\(badgeCount)")
                        .font(.system(size: 10, weight: .bold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 5)
                        .frame(minWidth: 17, minHeight: 17)
                        .background(Capsule().fill(PulseTheme.emberRed))
                }
                Spacer(minLength: 0)
                HStack(spacing: 2) {
                    Text(trailing)
                        .font(.system(size: 12))
                        .foregroundStyle(Color.white.opacity(0.40))
                    Image(systemName: "chevron.right")
                        .font(.system(size: 11, weight: .semibold))
                        .foregroundStyle(Color.white.opacity(0.30))
                }
            }
            .padding(.horizontal, 14)
            .frame(height: 44)
            .background(
                Capsule()
                    .fill(Color.white.opacity(0.05))
                    .overlay(Capsule().strokeBorder(Color.white.opacity(0.10), lineWidth: 1)),
            )
        }
        .buttonStyle(PulseButtonStyle())
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .accessibilityLabel("\(title) - \(trailing)")
    }
}

// ─────────────────────────────────────────────────────────────
// Conversation row (spec §7.4)
// ─────────────────────────────────────────────────────────────

#if DEBUG && targetEnvironment(simulator)
private struct ReferenceInboxAvatarEvidence: ViewModifier {
    let isDirect: Bool
    @State private var decoded = false

    func body(content: Content) -> some View {
        if PulseReferenceFixture.enabled && isDirect {
            content.onPreferenceChange(ReferenceAvatarDecodedKey.self) { decoded = $0 }
                .accessibilityValue(decoded ? "Signed avatar loaded" : "Initials")
        } else {
            content
        }
    }
}
#endif

private struct ConversationRow: View {
    let row: ChatRowModel
    let viewerId: String
    let archivedContext: Bool
    let entranceIndex: Int?
    let selectMode: Bool
    let selected: Bool
    let onPress: () -> Void
    let onLongPress: () -> Void
    let onPin: () -> Void
    let onArchive: () -> Void

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var entered = false
    @State private var swipeOpen = false
    @State private var swipeOffset: CGFloat = 0
    @State private var dragEngaged = false

    private static let revealWidth: CGFloat = 112
    private static let openThreshold: CGFloat = 56

    private var heatLevel: Int? {
        guard !row.isGroup, row.streakAtRisk == nil, row.streakCount >= 2 else { return nil }
        return row.streakCount >= 10 ? 3 : (row.streakCount >= 5 ? 2 : 1)
    }

    var body: some View {
        VStack(spacing: 0) {
            ZStack(alignment: .trailing) {
                // A transparent UIKit accessibility node can still be queried.
                // A settled, closed row owns no offstage action views at all.
                if !selectMode && (swipeOpen || (dragEngaged && swipeOffset < -4)) {
                    swipeTray
                }
                rowBody
                    .offset(x: swipeOffset)
            }
        }
        .padding(.horizontal, ChatMeasure.gutter)
        .opacity(entered ? 1 : 0)
        .offset(y: entered ? 0 : 14)
        .onAppear { playEntrance() }
    }

    private func playEntrance() {
        guard !entered else { return }
        guard let index = entranceIndex, !reduceMotion else {
            entered = true
            return
        }
        let delay = Double(min(index, 12)) * 0.028
        withAnimation(.spring(response: 0.32, dampingFraction: 0.9).delay(delay)) {
            entered = true
        }
    }

    // swipe-left glass chips (Pin/Unpin + Archive/Unarchive)
    private var swipeTray: some View {
        HStack(spacing: 6) {
            SwipeActionChip(
                icon: row.isPinned ? "pin.slash" : "pin",
                iconTint: row.isPinned ? PulseTheme.amber500 : PulseTheme.emberGlowTop,
                label: row.isPinned ? "Unpin" : "Pin",
                active: swipeOpen && !dragEngaged,
                identifier: "native-chat-swipe-pin-" + row.id,
                action: {
                    closeSwipe()
                    onPin()
                },
            )
            SwipeActionChip(
                icon: row.isArchived ? "archivebox" : "archivebox",
                iconTint: row.isArchived ? PulseTheme.amber500 : Color.white.opacity(0.80),
                label: row.isArchived ? "Unarchive" : "Archive",
                active: swipeOpen && !dragEngaged,
                identifier: "native-chat-swipe-archive-" + row.id,
                action: {
                    closeSwipe()
                    onArchive()
                },
            )
        }
        .allowsHitTesting(swipeOpen && !dragEngaged && !selectMode)
        .accessibilityHidden(!swipeOpen || dragEngaged || selectMode)
    }

    private func closeSwipe() {
        withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) {
            swipeOpen = false
            swipeOffset = 0
        }
    }

    private var swipeGesture: some Gesture {
        DragGesture(minimumDistance: 14)
            .onChanged { value in
                guard !selectMode else { return }
                // Vertical scroll wins until the drag is clearly horizontal.
                if !dragEngaged {
                    guard abs(value.translation.width) > abs(value.translation.height) else { return }
                    dragEngaged = true
                }
                let base: CGFloat = swipeOpen ? -Self.revealWidth : 0
                swipeOffset = min(0, max(-Self.revealWidth, base + value.translation.width))
            }
            .onEnded { value in
                guard dragEngaged || swipeOpen else { return }
                dragEngaged = false
                let base: CGFloat = swipeOpen ? -Self.revealWidth : 0
                let final = base + value.translation.width
                withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) {
                    swipeOpen = final <= -Self.openThreshold
                    swipeOffset = swipeOpen ? -Self.revealWidth : 0
                }
            }
    }

    private var rowBody: some View {
        Button(action: onPress) {
            HStack(alignment: .center, spacing: 12) {
                avatarBlock
                VStack(alignment: .leading, spacing: 4) {
                    titleLine
                    previewLine
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .padding(.horizontal, 6)
            .padding(.vertical, 7)
            .frame(minHeight: ChatMeasure.rowPitch)
            // One plane, with a section rhythm rather than a stack of cards.
            .background(alignment: .bottom) {
                Rectangle().fill(PulseSoftSurface.stroke.opacity(0.54)).frame(height: 1)
                    .padding(.leading, ChatMeasure.avatar + 18)
                    .allowsHitTesting(false)
            }
            .contentShape(RoundedRectangle(cornerRadius: 16, style: .continuous))
        }
        .buttonStyle(RowPressStyle(selectMode: selectMode))
        .scaleEffect(selectMode ? 0.985 : 1)
        .animation(.pulse(.pulseSnappy, reduceMotion: reduceMotion), value: selectMode)
        .onLongPressGesture(minimumDuration: 0.45) {
            guard !selectMode else { return }
            PulseHaptics.tap()
            if archivedContext {
                onLongPress()
            } else {
                onLongPress()
            }
        }
        .simultaneousGesture(swipeGesture)
        .accessibilityElement(children: .combine)
        .accessibilityLabel("\(row.name), \(row.time), \(row.previewText)")
        .accessibilityIdentifier("native-chat-row-" + row.id)
        .accessibilityActions {
            if !selectMode && !swipeOpen {
                Button(row.isPinned ? "Unpin" : "Pin", action: onPin)
                Button(row.isArchived ? "Unarchive" : "Archive", action: onArchive)
            }
        }
        #if DEBUG && targetEnvironment(simulator)
        .modifier(ReferenceInboxAvatarEvidence(isDirect: !row.isGroup))
        #endif
    }

    // avatar 56pt circle - ember presence dot / heat ring (EMB-I)
    private var avatarBlock: some View {
        ZStack {
            if let level = heatLevel {
                StreakHeatRing(level: level).scaleEffect(0.79)
            }
            RowAvatar(
                name: row.isGroup ? row.groupTitle : (row.dmName ?? row.name),
                colorName: row.isGroup ? nil : (row.dmColor ?? "emerald"),
                photoPath: row.photo,
                size: ChatMeasure.avatar,
                groupID: row.isGroup ? row.id : nil,
                avatarShape: .circle,
                showPresence: !row.isGroup && row.online,
                online: row.online,
                personID: row.isGroup ? nil : row.conv.members.first(where: { $0.id != viewerId })?.id,
            )
            if selectMode {
                SelectCheckmark(selected: selected)
                    .transition(.scale(scale: 0.4).combined(with: .opacity))
            }
        }
        .frame(width: ChatMeasure.avatar, height: ChatMeasure.avatar)
        .animation(.pulse(.pulseBouncy, reduceMotion: reduceMotion), value: selectMode)
    }

    private var titleLine: some View {
        HStack(alignment: .firstTextBaseline, spacing: 4) {
            Text(row.name)
                .font(.subheadline.weight(row.hasUnread ? .semibold : .medium))
                .tracking(-0.2)
                .foregroundStyle(PulseSoftSurface.ink)
                .lineLimit(1)
            Spacer(minLength: 8)
            streakChip
            Text(row.time)
                .font(.caption.weight(row.hasUnread ? .semibold : .regular))
                .monospacedDigit()
                .foregroundStyle(row.hasUnread ? PulseSoftSurface.ink : PulseSoftSurface.quiet)
        }
    }

    @ViewBuilder
    private var streakChip: some View {
        // Priority: at-risk > live > lost - never two at once (web R33-b/R37).
        if let risk = row.streakAtRisk, (risk.count ?? 0) >= 2 {
            StreakChipView(icon: "hourglass", text: "ends tonight", lost: false)
        } else if row.streakCount > 0 {
            StreakChipView(icon: "flame", text: "\(row.streakCount)", lost: false)
        } else if let lost = row.streakLost, (lost.count ?? 0) >= 2 {
            StreakChipView(icon: "flame", text: "streak lost", lost: true)
        }
    }

    @ViewBuilder
    private var previewLine: some View {
        HStack(spacing: 6) {
            previewContent
            Spacer(minLength: 8)
            if row.isPinned {
                Image(systemName: "pin.fill")
                    .font(.system(size: 11))
                    .foregroundStyle(PulseSoftSurface.quiet)
            }
            trailingStatus
        }
    }

    @ViewBuilder
    private var previewContent: some View {
        if row.typing {
            HStack(spacing: 6) {
                RowTypingDots()
                Text("typing…")
                    .font(.system(size: 14, weight: .medium).italic())
                    .foregroundStyle(PulseSoftSurface.accent)
            }
            .lineLimit(1)
        } else if let draft = row.draft, !draft.isEmpty {
            HStack(spacing: 4) {
                Image(systemName: "pencil")
                    .font(.system(size: 11))
                    .foregroundStyle(PulseSoftSurface.accent)
                Text("Draft:")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(PulseSoftSurface.accent)
                Text(draft)
                    .font(.system(size: 14).italic())
                    .foregroundStyle(PulseSoftSurface.quiet)
                    .lineLimit(1)
            }
        } else {
            (Text(row.previewPrefix).foregroundColor(PulseSoftSurface.quiet)
                + Text(row.previewText).foregroundColor(PulseSoftSurface.quiet).italic(row.previewDeleted))
                .font(.footnote.weight(row.hasUnread ? .medium : .regular))
                .lineLimit(1)
        }
    }

    @ViewBuilder
    private var trailingStatus: some View {
        let unreadCount = row.unreadCount
        if row.hasUnread && !row.isMuted {
            if unreadCount > 0 {
                RowUnreadBadge(count: unreadCount)
                    .animation(.pulse(.pulseBouncy, reduceMotion: reduceMotion), value: unreadCount)
            } else {
                Circle()
                    .fill(PulseTheme.emberRed)
                    .frame(width: 12, height: 12)
                    .overlay(Circle().strokeBorder(PulseTheme.emberDotRing, lineWidth: 2))
                    .padding(.horizontal, 3)
                    .accessibilityLabel("Marked as unread")
                    .animation(.pulse(.pulseBouncy, reduceMotion: reduceMotion), value: row.manualUnread)
            }
        } else if row.isMuted {
            MutedChip(unreadCount: unreadCount)
        }
    }
}

/// Row press style - slight scale + press overlay, web 0.975 tap.
private struct RowPressStyle: ButtonStyle {
    let selectMode: Bool
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .overlay {
                if configuration.isPressed {
                    RoundedRectangle(cornerRadius: 16, style: .continuous)
                        .fill(PulseTheme.pressOverlay)
                        .allowsHitTesting(false)
                        .accessibilityHidden(true)
                }
            }
            .scaleEffect(
                configuration.isPressed && !reduceMotion ? (selectMode ? 0.96 : 0.975) : 1,
            )
            .animation(.pulse(.pulseSnappy, reduceMotion: reduceMotion), value: configuration.isPressed)
    }
}

private extension Text {
    func italic(_ active: Bool) -> Text {
        active ? self.italic() : self
    }
}

/// 3 bouncing 3.5pt emerald dots (web typing indicator).
struct RowTypingDots: View {
    @State private var animating = false

    var body: some View {
        HStack(spacing: 3) {
            ForEach(0..<3, id: \.self) { index in
                Circle()
                    .fill(PulseTheme.emberOnline)
                    .frame(width: 3.5, height: 3.5)
                    .offset(y: animating ? -2.5 : 0)
                    .opacity(animating ? 1 : 0.45)
                    .animation(
                        .easeInOut(duration: 0.45)
                            .repeatForever(autoreverses: true)
                            .delay(Double(index) * 0.15),
                        value: animating,
                    )
            }
        }
        .onAppear { animating = true }
        .accessibilityHidden(true)
    }
}

/// Streak chip - amber live count / "ends tonight" / rose lost.
private struct StreakChipView: View {
    let icon: String
    let text: String
    let lost: Bool

    var body: some View {
        HStack(spacing: 3) {
            Image(systemName: icon)
                .font(.system(size: 10))
            Text(text)
        }
        .font(.system(size: 10, weight: .bold))
        .foregroundStyle(lost ? PulseTheme.rose400 : PulseTheme.amber600)
        .padding(.horizontal, 7)
        .padding(.vertical, 2)
        .background(
            Capsule().fill(lost ? PulseTheme.rose500.opacity(0.07) : PulseTheme.amber500.opacity(0.10)),
        )
        .overlay(
            Capsule().strokeBorder(
                lost ? PulseTheme.rose500.opacity(0.20) : PulseTheme.amber500.opacity(0.20),
                lineWidth: 1,
            ),
        )
    }
}

/// Swipe-reveal glass chip - 48pt icon + 9pt label.
private struct SwipeActionChip: View {
    let icon: String
    let iconTint: Color
    let label: String
    let active: Bool
    let identifier: String
    let action: () -> Void

    @ViewBuilder var body: some View {
        if active {
            Button(action: action) { artwork }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel(label)
                .accessibilityIdentifier(identifier)
        } else {
            // During a drag, paint the reveal but do not create an actionable node.
            artwork.accessibilityHidden(true).allowsHitTesting(false)
        }
    }

    private var artwork: some View {
        VStack(spacing: 2) {
            Image(systemName: icon)
                .font(.system(size: 15, weight: .medium))
                .foregroundStyle(iconTint)
            Text(label)
                .font(.system(size: 9, weight: .semibold))
                .foregroundStyle(PulseTheme.textSecondary)
        }
        .frame(width: 48, height: 48)
        .background(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(Color.white.opacity(0.10)),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .strokeBorder(Color.white.opacity(0.12), lineWidth: 1),
        )
    }
}

/// Telegram-style select check circle over the avatar.
private struct SelectCheckmark: View {
    let selected: Bool

    var body: some View {
        ZStack {
            Circle()
                .fill(selected ? PulseTheme.emberGlowBottom : PulseTheme.emberChrome.opacity(0.60))
                .overlay(
                    Circle().strokeBorder(
                        selected ? Color.white.opacity(0.70) : Color.white.opacity(0.60),
                        lineWidth: 2,
                    ),
                )
            if selected {
                Image(systemName: "checkmark")
                    .font(.system(size: 11, weight: .bold))
                    .foregroundStyle(.white)
            }
        }
        .frame(width: 24, height: 24)
    }
}

// ─────────────────────────────────────────────────────────────
// Multi-select floating bar (spec §7.5)
// ─────────────────────────────────────────────────────────────

private struct MultiSelectBar: View {
    let count: Int
    let archivePending: Bool
    let mutePending: Bool
    let readPending: Bool
    let onArchive: () -> Void
    let onMute: () -> Void
    let onRead: () -> Void
    let onExit: () -> Void

    var body: some View {
        HStack(spacing: 2) {
            Text("\(count) selected")
                .font(.system(size: 12, weight: .bold).monospacedDigit())
                .foregroundStyle(PulseTheme.textPrimary)
                .padding(.leading, 8)
                .padding(.trailing, 4)
            barAction(icon: "archivebox", pending: archivePending, label: "Archive selected chats", action: onArchive)
            barAction(icon: "bell.slash", pending: mutePending, label: "Mute selected chats for 8 hours", action: onMute)
            barAction(icon: "checkmark.double", pending: readPending, label: "Mark selected chats read", action: onRead)
            Button(action: onExit) {
                Image(systemName: "xmark")
                    .font(.system(size: 15, weight: .medium))
                    .foregroundStyle(PulseTheme.textTertiary)
                    .frame(width: 40, height: 40)
                    .contentShape(Circle())
            }
            .buttonStyle(PulseButtonStyle())
            .accessibilityLabel("Exit multi-select")
        }
        .padding(6)
        .background(
            Capsule()
                .fill(PulseTheme.emberChrome.opacity(0.96))
                .overlay(Capsule().strokeBorder(Color.white.opacity(0.10), lineWidth: 1)),
        )
        .shadow(color: .black.opacity(0.35), radius: 18, y: 8)
        .padding(.horizontal, 16)
        .padding(.bottom, 12)
    }

    private func barAction(icon: String, pending: Bool, label: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Group {
                if pending {
                    ProgressView()
                        .controlSize(.small)
                        .tint(PulseTheme.textPrimary)
                } else {
                    Image(systemName: icon)
                        .font(.system(size: 15, weight: .medium))
                }
            }
            .foregroundStyle(PulseTheme.textPrimary)
            .frame(width: 40, height: 40)
            .contentShape(Circle())
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(pending)
        .accessibilityLabel(label)
    }
}

// ─────────────────────────────────────────────────────────────
// Search message hit row (spec §10)
// ─────────────────────────────────────────────────────────────

/// The Inbox renders a signed page alongside local data. A missing or
/// stale page is never a confirmed empty message history.
enum InboxMessageSearchPresentation: Equatable {
    case idle, shortQuery, searching, unavailable, failure(String)
    case empty(hasPage: Bool), matches

    static func term(_ raw: String) -> String { raw.trimmingCharacters(in: .whitespaces) }

    init(live: String, requested: String, isSearching: Bool, error: String?, visibleCount: Int?,
         hasOlder: Bool, hasNewer: Bool) {
        let term = Self.term(live)
        if term.isEmpty { self = .idle }
        else if term.count < 2 { self = .shortQuery }
        else if isSearching { self = .searching }
        else if term != requested { self = .unavailable }
        else if let error { self = .failure(error) }
        else if let visibleCount { self = visibleCount == 0 ? .empty(hasPage: hasOlder || hasNewer) : .matches }
        else { self = .unavailable }
    }
}

/// Search hits use the original string's indices (case folding may expand
/// a Unicode grapheme). Visual wrapping and VoiceOver use the same excerpt.
struct InboxSearchExcerpt: Equatable {
    let before: String
    let match: String
    let after: String
    var readingText: String { before + match + after }

    init(content: String, query: String) {
        let needle = query.trimmingCharacters(in: .whitespaces)
        guard !needle.isEmpty, let range = content.range(of: needle, options: [.caseInsensitive, .diacriticInsensitive]) else {
            before = String(content.prefix(88))
            match = ""
            after = content.count > 88 ? "…" : ""
            return
        }
        let start = content.index(range.lowerBound, offsetBy: -24, limitedBy: content.startIndex) ?? content.startIndex
        let end = content.index(start, offsetBy: 88, limitedBy: content.endIndex) ?? content.endIndex
        let matchedEnd = min(end, range.upperBound)
        before = (start == content.startIndex ? "" : "…") + String(content[start..<range.lowerBound])
        match = String(content[range.lowerBound..<matchedEnd])
        after = String(content[matchedEnd..<end]) + (end == content.endIndex ? "" : "…")
    }
}

private struct SearchMessageRowView: View {
    let hit: WireSearchMessage
    let query: String
    let isOpening: Bool
    let onPress: () -> Void
    @Environment(\.pulseBotanicalTheme) private var theme

    private var seasonal: Bool { theme.usesSeasonalChatChrome }
    private var accent: Color { seasonal ? PulseTheme.emberGlowTop : PulseSoftSurface.accent }
    private var ink: Color { seasonal ? PulseTheme.emberText : PulseSoftSurface.ink }
    private var quiet: Color { seasonal ? PulseTheme.emberText.opacity(0.77) : PulseSoftSurface.quiet }
    private var room: String { hit.conversationName ?? "Chat" }
    private var sender: String? { (hit.anon == true || hit.sender != nil) ? hit.searchSenderName : nil }
    private var stamp: String { PulseFormat.listStamp(hit.createdAt) }
    private var excerpt: InboxSearchExcerpt {
        let existing = hit.interactionPreview ?? hit.content ?? ""
        if hit.deletedAt != nil { return .init(content: "Deleted message", query: "") }
        if hit.filePath != nil && !existing.localizedCaseInsensitiveContains(query) {
            return .init(content: hit.fileName.map { "Document: " + $0 } ?? (existing.isEmpty ? "Document" : existing), query: query)
        }
        if hit.imagePath != nil && existing.isEmpty { return .init(content: "Photo", query: "") }
        return .init(content: existing.isEmpty ? "Message" : existing, query: query)
    }

    var body: some View {
        Button(action: onPress) {
            HStack(alignment: .top, spacing: 9) {
                RowAvatar(name: hit.searchSenderName, colorName: hit.anon == true ? nil : hit.sender?.color,
                    photoPath: hit.anon == true ? nil : hit.sender?.avatar,
                    size: 36, personID: hit.anon == true ? nil : hit.sender?.id)
                    .accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 4) {
                    Text(room).font(.subheadline.weight(.semibold)).foregroundStyle(ink)
                    hitMetadata
                    Text(attributedExcerpt).font(.callout)
                        .lineLimit(3).foregroundStyle(ink)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .fixedSize(horizontal: false, vertical: true)
                if isOpening { ProgressView().tint(accent).controlSize(.small).accessibilityHidden(true) }
                else { ChatInk.chevronRight.glyph(13).foregroundStyle(quiet) }
            }
            .padding(.horizontal, 3)
            .padding(.vertical, 8)
            .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("Message in \(room)")
        .accessibilityValue(([sender, stamp.isEmpty ? nil : stamp, excerpt.readingText]).compactMap { $0 }.joined(separator: ", "))
        .accessibilityHint(isOpening ? "Opening result" : "Opens this message in its chat")
    }

    private var hitMetadata: some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 5) { hitMetadataParts }.fixedSize(horizontal: true, vertical: false)
            VStack(alignment: .leading, spacing: 2) { hitMetadataParts }
        }
        .font(.caption).foregroundStyle(quiet)
    }

    @ViewBuilder private var hitMetadataParts: some View {
        if let sender { Text(sender) }
        if !stamp.isEmpty { Text(stamp).monospacedDigit() }
    }

    private var attributedExcerpt: AttributedString {
        var highlighted = AttributedString(excerpt.match)
        highlighted.foregroundColor = accent
        highlighted.inlinePresentationIntent = .stronglyEmphasized
        return AttributedString(excerpt.before) + highlighted + AttributedString(excerpt.after)
    }
}

/// Bounded snippet window with the current theme's match color.
/// Highlighted message snippet shared by the chats search AND the Wave 1
/// in-room search panel (internal so ChatRoomView can reuse the rhythm).
struct HighlightedSnippet: View {
    let content: String
    let query: String
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var matchInk: Color {
        botanicalTheme.seasonalAppearance == nil ? PulseTheme.accent : PulseTheme.emberGlowTop
    }

    var body: some View {
        let window = Self.window(content: content, query: query.lowercased())
        return HStack(spacing: 0) {
            if window.clippedHead {
                Text("…").foregroundStyle(PulseTheme.zinc(300))
            }
            if let match = window.matchRange {
                Text(window.body[window.body.startIndex..<match.lowerBound])
                Text(window.body[match.lowerBound..<match.upperBound])
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(matchInk)
                    .background(
                        RoundedRectangle(cornerRadius: 3)
                            .fill(matchInk.opacity(0.18)),
                    )
                Text(window.body[match.upperBound..<window.body.endIndex])
            } else {
                Text(window.body)
            }
            if window.clippedTail {
                Text("…").foregroundStyle(PulseTheme.zinc(300))
            }
        }
        .font(.system(size: 13))
        .foregroundStyle(PulseTheme.textSecondary)
        .lineLimit(1)
        .accessibilityLabel(content)
        .animation(nil, value: query)
    }

    struct Window {
        var body: Substring
        var matchRange: Range<Substring.Index>?
        var clippedHead = false
        var clippedTail = false
    }

    /// Internal (not private) so PulseTests can pin the ≤64-window math.
    static func window(content: String, query: String) -> Window {
        let lower = content.lowercased()
        guard let found = lower.range(of: query), !query.isEmpty else {
            // No highlightable hit - show a plain head clip.
            if content.count > 64 {
                let head = content.prefix(64)
                return Window(body: Substring(head), matchRange: nil, clippedTail: true)
            }
            return Window(body: Substring(content), matchRange: nil)
        }
        let idx = lower.distance(from: lower.startIndex, to: found.lowerBound)
        var from = content.startIndex
        var clippedHead = false
        if idx > 28 {
            from = content.index(content.startIndex, offsetBy: idx - 24)
            clippedHead = true
        }
        let matchEnd = content.index(from, offsetBy: min(query.count, content.distance(from: from, to: content.endIndex)))
        var to = content.endIndex
        var clippedTail = false
        if content.distance(from: matchEnd, to: content.endIndex) > 28 {
            to = content.index(matchEnd, offsetBy: 28)
            clippedTail = true
        }
        let body = content[from..<to]
        let localStart = body.index(body.startIndex, offsetBy: idx - content.distance(from: content.startIndex, to: from))
        let localEnd = body.index(localStart, offsetBy: query.count)
        return Window(body: body, matchRange: localStart..<localEnd, clippedHead: clippedHead, clippedTail: clippedTail)
    }
}

// ─────────────────────────────────────────────────────────────
// Skeleton · Empty · Error (spec §11)
// ─────────────────────────────────────────────────────────────

private struct ChatsSkeletonView: View {
    var body: some View {
        ScrollView {
            PulseConversationLoadingRows(count:6,title:"Loading conversations")
                .padding(.horizontal,12).padding(.top,8)
        }
    }
}

/// Empty state - ember glass card, warm glow, EmptyChats illustration.
private struct EmptyChatsCard: View {
    let onSayHi: () -> Void
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var entered = false

    var body: some View {
        VStack(spacing: 16) {
            ZStack {
                Circle()
                    .fill(
                        RadialGradient(
                            colors: [PulseTheme.emberGlowBottom.opacity(0.28), .clear],
                            center: .center, startRadius: 0, endRadius: 80,
                        ),
                    )
                    .frame(width: 160, height: 160)
                    .blur(radius: 6)
                    .offset(y: -60)
                VStack(spacing: 16) {
                    Image("EmptyChats")
                        .resizable()
                        .scaledToFill()
                        .frame(width: 144, height: 144)
                        .clipShape(RoundedRectangle(cornerRadius: 24, style: .continuous))
                        .overlay(
                            RoundedRectangle(cornerRadius: 24, style: .continuous)
                                .strokeBorder(Color.white.opacity(0.5), lineWidth: 1),
                        )
                        .shadow(color: .black.opacity(0.35), radius: 8, y: 4)
                    VStack(spacing: 4) {
                        Text("No conversations yet")
                            .font(.system(size: 16, weight: .semibold))
                            .tracking(-0.2)
                            .foregroundStyle(.white)
                        Text("Your next great chat is one tap away. Find someone and break the ice.")
                            .font(.system(size: 13))
                            .foregroundStyle(PulseTheme.textSecondary)
                            .multilineTextAlignment(.center)
                            .frame(maxWidth: 240)
                    }
                    Button(action: onSayHi) {
                        HStack(spacing: 6) {
                            Text("Say hi to someone")
                            Image(systemName: "arrow.right")
                        }
                        .font(.system(size: 14, weight: .semibold))
                        .foregroundStyle(PulseTheme.activeUiTheme.seasonalAppearance == nil ? Color.white : PulseTheme.emberChrome)
                        .padding(.horizontal, 20)
                        .frame(height: 40)
                        .background(Capsule().fill(PulseTheme.emberSignalGradient))
                    }
                    .buttonStyle(PulseButtonStyle())
                    .accessibilityLabel("Say hi to someone - open contacts")
                }
                .padding(.horizontal, 24)
                .padding(.vertical, 32)
            }
        }
        .frame(maxWidth: 300)
        .background(
            RoundedRectangle(cornerRadius: 28, style: .continuous)
                .fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.05))),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 28, style: .continuous)
                .strokeBorder(PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.10)), lineWidth: 1),
        )
        .opacity(entered ? 1 : 0)
        .offset(y: entered ? 0 : 14)
        .onAppear {
            withAnimation(.pulse(.pulseSoft, reduceMotion: reduceMotion)) {
                entered = true
            }
        }
        .padding(.top, 40)
    }
}

private struct ErrorCard: View {
    let message: String
    let onRetry: () -> Void

    var body: some View {
        VStack(spacing: 12) {
            Image(systemName: "wifi.exclamationmark")
                .font(.system(size: 30, weight: .light))
                .foregroundStyle(PulseTheme.textTertiary)
            Text("Could not reach the gateway")
                .font(.system(size: 16, weight: .semibold))
                .foregroundStyle(PulseTheme.titleOnPanel)
            Text(message)
                .font(.system(size: 13))
                .foregroundStyle(PulseTheme.textSecondary)
                .multilineTextAlignment(.center)
                .lineLimit(3)
            Button(action: onRetry) {
                Text("Retry")
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(.white)
                    .padding(.horizontal, 24)
                    .frame(height: 40)
                    .background(Capsule().fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.10))))
                    .overlay(Capsule().strokeBorder(PulseTheme.emberQuietRim(fallback: Color.white.opacity(0.12)), lineWidth: 1))
            }
            .buttonStyle(PulseButtonStyle())
        }
        .frame(maxWidth: 300)
        .padding(.horizontal, 24)
        .padding(.vertical, 32)
        .background(
            RoundedRectangle(cornerRadius: 28, style: .continuous)
                .fill(PulseTheme.emberQuietFill(fallback: Color.white.opacity(0.05))),
        )
        .overlay(
            RoundedRectangle(cornerRadius: 28, style: .continuous)
                .strokeBorder(Color.white.opacity(0.10), lineWidth: 1),
        )
        .padding(.top, 40)
    }
}

// ─────────────────────────────────────────────────────────────
// Row action sheet (spec §8)
// ─────────────────────────────────────────────────────────────

private struct ChatActionSheet: View {
    let conversation: WireConversationSummary
    @ObservedObject var session: PulseSession
    let onChanged: () -> Void

    enum SheetView { case actions, mute }
    @State private var view: SheetView = .actions
    @State private var confirmClear = false
    @State private var exportPending = false
    @State private var clearPending = false
    private struct ExportScope {
        let client: PulseAPIClient
        let store: PulseStore?
        let generation: UUID
    }
    @State private var shareURL: URL?
    @State private var exportScope: ExportScope?
    @State private var bulkTask: Task<Void, Never>?
    @State private var bulkError: String?

    @Environment(\.dismiss) private var dismiss

    private var viewerId: String { session.viewer?.id ?? "" }
    private var typing: Bool {
        !session.typers(in: conversation.id, excluding: session.viewer?.id).isEmpty
    }
    private var title: String {
        conversation.name
            ?? conversation.members.first(where: { $0.id != viewerId })?.name
            ?? conversation.members.first?.name
            ?? "Conversation"
    }
    private var subtitle: String {
        if typing { return "typing…" }
        if let draft = conversation.myDraft, !draft.isEmpty { return "Draft: \(draft)" }
        return "\(conversation.members.count) member\(conversation.members.count == 1 ? "" : "s")"
    }
    private var mutedNow: Bool { conversation.isMutedNow }

    private var chatMenuMaterial: AnyShapeStyle {
        switch PulseTheme.activeUiTheme {
        case .sakura, .birch, .winter: return AnyShapeStyle(PulseTheme.neoCard)
        default: return AnyShapeStyle(Material.ultraThinMaterial)
        }
    }

    var body: some View {
        VStack(spacing: 4) {
            sheetHeader
            if view == .actions {
                actionRows
            } else {
                muteStrip
            }
            if exportPending || clearPending {
                Text(exportPending ? "Reading complete history…" : "Reading history and confirming deletions…")
                    .font(.caption).foregroundStyle(.secondary)
            }
            if let bulkError { Text(bulkError).font(.caption).foregroundStyle(.red) }
        }
        .padding(.top, 20)
        .padding(.horizontal, 14)
        .padding(.bottom, 24)
        .frame(maxWidth: 340)
        .frame(maxWidth: .infinity)
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
        .presentationBackground(chatMenuMaterial)
        .confirmationDialog(
            "Clear this chat?",
            isPresented: $confirmClear,
            titleVisibility: .visible,
        ) {
            Button("Clear chat", role: .destructive, action: { startBulk(export: false) })
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("This deletes your eligible messages for everyone. Older messages and other people’s messages stay. This can’t be undone. Closing stops further requests, but confirmed deletions remain.")
        }
        .sheet(isPresented: Binding(get: { shareURL != nil }, set: { if !$0 { shareURL = nil; exportScope = nil } })) {
            if let shareURL, let exportScope,
               session.ownsSignedRoomRead(exportScope.client, generation: exportScope.generation, store: exportScope.store) {
                ActivityShareSheet(items: [shareURL])
            } else {
                Text("This chat export is no longer available.")
                    .onAppear { discardQueuedExport() }
            }
        }
        .onAppear { view = .actions }
        .onChange(of: session.sessionGeneration) { _ in bulkTask?.cancel(); discardQueuedExport(); dismiss() }
        .onDisappear { bulkTask?.cancel() }
    }

    private var sheetHeader: some View {
        HStack(spacing: 12) {
            RowAvatar(
                name: title,
                colorName: conversation.members.first(where: { $0.id != viewerId })?.color,
                photoPath: conversation.isGroup ? conversation.photo : conversation.members.first(where: { $0.id != viewerId })?.avatar,
                size: 44,
                groupID: conversation.isGroup ? conversation.id : nil,
                personID: conversation.isGroup ? nil : conversation.members.first(where: { $0.id != viewerId })?.id,
            )
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.system(size: 15, weight: .semibold))
                    .foregroundStyle(PulseTheme.titleOnPanel)
                    .lineLimit(1)
                Text(subtitle)
                    .font(.system(size: 12))
                    .foregroundStyle(PulseTheme.textTertiary)
                    .lineLimit(1)
            }
            Spacer(minLength: 0)
        }
        .padding(.bottom, 10)
    }

    private var actionRows: some View {
        VStack(spacing: 2) {
            sheetRow(
                icon: conversation.isPinned ? "pin.slash" : "pin",
                tint: PulseTheme.textPrimary,
                label: conversation.isPinned ? "Unpin from top" : "Pin to top",
            ) {
                Task { await togglePin() }
            }
            sheetRow(
                icon: conversation.isArchived ? "archivebox" : "archivebox.fill",
                tint: PulseTheme.textPrimary,
                label: conversation.isArchived ? "Unarchive chat" : "Archive chat",
            ) {
                Task { await toggleArchive() }
            }
            sheetRow(
                icon: conversation.manualUnread ? "envelope.open" : "envelope.badge",
                tint: PulseTheme.textPrimary,
                label: conversation.manualUnread ? "Clear unread reminder" : "Mark as unread",
            ) {
                Task { await toggleMarkUnread() }
            }
            sheetRow(icon: "checkmark.circle", tint: PulseTheme.textPrimary, label: "Mark as read") {
                Task { await markConversationRead() }
            }
            if mutedNow {
                sheetRow(icon: "bell", tint: PulseTheme.textPrimary, label: "Unmute notifications") {
                    Task { await setMuted(until: nil) }
                }
            } else {
                sheetRow(icon: "bell.slash", tint: PulseTheme.textPrimary, label: "Mute notifications", trailing: "chevron.right") {
                    withAnimation(.pulse(.pulseSnappy, reduceMotion: PulseMotion.reduceMotion)) { view = .mute }
                }
            }
            Divider().background(PulseTheme.hairlineSoft).padding(.vertical, 6)
            sheetRow(icon: "square.and.arrow.up", tint: PulseTheme.textPrimary, label: "Export chat (.txt)") {
                startBulk(export: true)
            }
            .disabled(exportPending || clearPending)
            sheetRow(icon: "trash", tint: PulseTheme.rose500, label: "Clear chat…") {
                confirmClear = true
            }
            .disabled(exportPending || clearPending)
            Divider().background(PulseTheme.hairlineSoft).padding(.vertical, 6)
            sheetRow(icon: "xmark", tint: PulseTheme.textTertiary, label: "Close") {
                dismiss()
            }
        }
    }

    private var muteStrip: some View {
        VStack(spacing: 2) {
            HStack(spacing: 6) {
                mutePreset("8 hours", until: "8h")
                mutePreset("1 week", until: "1w")
                mutePreset("Always", until: "always")
            }
            sheetRow(icon: "chevron.left", tint: PulseTheme.textPrimary, label: "Back") {
                withAnimation(.pulse(.pulseSnappy, reduceMotion: PulseMotion.reduceMotion)) { view = .actions }
            }
        }
    }

    private func mutePreset(_ label: String, until: String) -> some View {
        Button {
            PulseHaptics.tap()
            Task { await setMuted(until: until) }
        } label: {
            Text(label)
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(PulseTheme.textPrimary)
                .frame(maxWidth: .infinity, minHeight: 36)
                .background(Capsule().fill(PulseTheme.chipFill))
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel("Mute for \(label)")
    }

    private func sheetRow(
        icon: String,
        tint: Color,
        label: String,
        trailing: String? = nil,
        action: @escaping () -> Void,
    ) -> some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Image(systemName: icon)
                    .font(.system(size: 15, weight: .medium))
                    .foregroundStyle(tint)
                    .frame(width: 22)
                Text(label)
                    .font(.system(size: 14, weight: .medium))
                    .foregroundStyle(tint)
                Spacer(minLength: 0)
                if let trailing {
                    Image(systemName: trailing)
                        .font(.system(size: 11, weight: .semibold))
                        .foregroundStyle(PulseTheme.textTertiary)
                }
            }
            .padding(.horizontal, 12)
            .frame(minHeight: 42)
            .contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityLabel(label)
    }

    // ── actions (exact verbs + bodies per spec §14) ─────────

    private func togglePin() async {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        PulseHaptics.tap()
        dismiss()
        do {
            try await client.setPinned(conversationId: conversation.id, pinned: !conversation.isPinned)
            await MainActor.run { guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }; onChanged() }
        } catch {
            await MainActor.run { guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }; session.toasts.show("Could not update the pin") }
        }
    }

    private func toggleArchive() async {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        PulseHaptics.tap()
        dismiss()
        do {
            try await client.archive(conversationId: conversation.id, archived: !conversation.isArchived)
            await MainActor.run {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                session.toasts.show(conversation.isArchived ? "Chat unarchived" : "Chat archived")
                onChanged()
            }
        } catch {
            await MainActor.run { guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }; session.toasts.show("Could not update the archive") }
        }
    }

    private func markConversationRead() async {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        PulseHaptics.tap()
        dismiss()
        defer {
            if session.ownsSignedRoomRead(client, generation: epoch, store: store) {
                session.reconcileReadAction(conversation.id, all: true, epoch: epoch)
            }
            if !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) { onChanged() }
        }
        do {
            try await client.markRead(conversationId: conversation.id, privateRead: !session.mayShareOutgoingReadReceipt)
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        } catch {
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            session.toasts.show("Could not confirm marking this chat read")
        }
    }

    private func toggleMarkUnread() async {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        PulseHaptics.tap()
        dismiss()
        defer {
            if session.ownsSignedRoomRead(client, generation: epoch, store: store) {
                session.reconcileReadAction(conversation.id, all: false, epoch: epoch)
            }
            if !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) { onChanged() }
        }
        do {
            try await client.markUnread(conversationId: conversation.id, on: !conversation.manualUnread)
        } catch {
            await MainActor.run { guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }; session.toasts.show("Could not update the unread flag") }
        }
    }

    private func setMuted(until preset: String?) async {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        PulseHaptics.tap()
        dismiss()
        do {
            let receipt = try await client.setMuted(conversationId: conversation.id, until: preset)
            await MainActor.run {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                if let preset {
                    if preset == "always" {
                        session.toasts.show("Muted - always")
                    } else {
                        if let until = receipt.date { session.toasts.show("Muted until \(PulseFormat.listStamp(until))") }
                    }
                } else {
                    session.toasts.show("Notifications unmuted")
                }
                onChanged()
            }
        } catch {
            await MainActor.run { guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }; session.toasts.show("Could not update the mute") }
        }
    }

    @MainActor private func startBulk(export: Bool) {
        guard !exportPending, !clearPending else { return }
        let epoch = session.sessionGeneration
        exportPending = export; clearPending = !export; bulkError = nil
        bulkTask = Task { @MainActor in
            defer { exportPending = false; clearPending = false }
            guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
            if export { await exportChat() } else { await clearChat() }
        }
    }

    /// A failed history page must never produce a successful partial export.
    @MainActor private func exportChat() async {
        guard session.ready, session.viewer != nil else { return }
        Self.sweepStaleExports()
        let epoch = session.sessionGeneration, client = session.api, store = session.store
        func current() -> Bool { session.ownsSignedRoomRead(client, generation: epoch, store: store) }
        guard current() else { return }
        var output: URL?
        var accepted = false
        defer { if !accepted, let output { try? FileManager.default.removeItem(at: output.deletingLastPathComponent()) } }
        do {
            try Task.checkCancellation()
            let directory = FileManager.default.temporaryDirectory.appendingPathComponent("pulse-export-" + UUID().uuidString)
            let fileURL = directory.appendingPathComponent(Self.exportFileName(title: title))
            output = fileURL // cleanup also covers a failed create/open/write
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
            guard FileManager.default.createFile(atPath: fileURL.path, contents: nil) else {
                throw PulseAPIClient.Failure(kind: .server, message: "Couldn't create an export file.")
            }
            let handle = try FileHandle(forWritingTo: fileURL)
            defer { try? handle.close() }
            func write(_ text: String) throws { try handle.write(contentsOf: Data(text.utf8)) }
            try write("Pulse - chat export\nChat: \(title)\nExported: \(Date())\n")
            try write("Attachments, view-once messages, and protected text are not included.\n\n")
            let formatter = DateFormatter()
            formatter.dateFormat = "yyyy-MM-dd HH:mm"
            var count = 0
            try await client.streamHistory(conversationId: conversation.id, isCurrent: current) { rows in
                try Task.checkCancellation()
                guard current() else { throw CancellationError() }
                for message in rows where PulseRemediationLogic.isAlive(message.expiresAt) {
                    let who = message.anon == true ? (message.anonAlias ?? "Anonymous") : (message.sender?.name ?? "Unknown")
                    try write("[\(formatter.string(from: PulseFormat.date(message.createdAt) ?? Date()))] \(who): \(Self.transcriptBody(message))\n")
                    count += 1
                }
            }
            try write("\nMessages exported: \(count)\n")
            try handle.synchronize()
            try handle.close()
            try Task.checkCancellation()
            guard current() else { return }
            accepted = true
            exportScope = ExportScope(client: client, store: store, generation: epoch)
            shareURL = fileURL
            session.toasts.show("Chat exported - Saved \(fileURL.lastPathComponent)")
        } catch is CancellationError { return } catch {
            guard current() else { return }
            bulkError = RoomViewModel.describe(error)
        }
    }

    @MainActor private func discardQueuedExport() {
        if let shareURL { try? FileManager.default.removeItem(at: shareURL.deletingLastPathComponent()) }
        shareURL = nil
        exportScope = nil
    }

    /// Sweep older temporary copies before creating a fresh export.
    private static func sweepStaleExports() {
        let files = (try? FileManager.default.contentsOfDirectory(
            at: FileManager.default.temporaryDirectory, includingPropertiesForKeys: [.contentModificationDateKey])) ?? []
        let cutoff = Date().addingTimeInterval(-24 * 60 * 60)
        for file in files where file.lastPathComponent.hasPrefix("pulse-export-") {
            let modified = (try? file.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast
            if modified < cutoff { try? FileManager.default.removeItem(at: file) }
        }
    }

    /// Skip only exact server policy refusals. An ambiguous result or a
    /// scope change is never permission to proceed to another message.
    @MainActor private func clearChat() async {
        guard session.ready, let owner = session.viewer?.id, let store = session.store else { return }
        let epoch=session.sessionGeneration,client=session.api,room=conversation.id
        let go = session.usesGoRealtime
        var confirmed=0,alreadyDeleted=0,outsideWindow=0,expired=0
        func current() -> Bool {
            session.ownsSignedRoomRead(client, generation: epoch, store: store) && session.usesGoRealtime == go
        }
        func requireScope() throws {
            try Task.checkCancellation()
            guard current() else{
                throw CancellationError()
            }
        }
        func summary()->String{
            var parts:[String]=[]
            if confirmed>0{parts.append("Confirmed \(confirmed) deletions.")}
            if alreadyDeleted>0{parts.append("\(alreadyDeleted) already deleted.")}
            if outsideWindow>0{parts.append("\(outsideWindow) older messages were left in the chat.")}
            if expired>0{parts.append("\(expired) messages had expired.")}
            return parts.joined(separator:" ")
        }
        do {
            try requireScope()
            let history=try await client.fullHistory(conversationId: room, isCurrent: current)
            try requireScope()
            guard history.allSatisfy({$0.conversationId==room && !$0.id.isEmpty && !$0.id.hasPrefix("local_")}) else{
                throw PulseAPIClient.Failure(kind:.validation,message:"Chat history didn’t match this conversation.")
            }
            for message in history where message.senderId==owner && message.deletedAt==nil {
                try requireScope()
                do{
                    let response=try await client.deleteOwnMessageWithReceipt(id: message.id, expectedRoom: room)
                    try requireScope()
                    let tombstone=response.message
                    guard tombstone.conversationId == room, (!go || response.receipt != nil) else{
                        throw PulseAPIClient.Failure(kind:.validation,message:"Deletion was not confirmed for this chat.")
                    }
                    try session.recordMessageMutation(tombstone)
                    if let receipt=response.receipt,!receipt.applied,receipt.matches(owner:owner,message:tombstone){
                        alreadyDeleted+=1
                    }else{confirmed+=1}
                }catch let failure as PulseAPIClient.Failure{
                    try requireScope()
                    switch failure.confirmedDeleteItemRefusal(owner:owner,room:room,id:message.id){
                    case .some("window_closed"): outsideWindow+=1
                    case .some("expired"): expired+=1
                    default: throw failure
                    }
                }
            }
            try requireScope()
            let result=summary()
            session.toasts.show(result.isEmpty ? "No messages to clear." : result)
            onChanged()
            dismiss()
        } catch is CancellationError { return } catch {
            guard (try? requireScope()) != nil else {return}
            let result=summary()
            bulkError=(result.isEmpty ? "" : result+" ")+RoomViewModel.describe(error)
            onChanged()
        }
    }

    // ── transcript building (web chats-actions.tsx parity) ──

    static func transcript(for conversation: WireConversationSummary, viewerId: String, messages: [WireChatMessage]) -> String {
        let title = conversation.name
            ?? conversation.members.first(where: { $0.id != viewerId })?.name
            ?? conversation.members.first?.name
            ?? "Conversation"
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd HH:mm"
        let messages = messages.filter { PulseRemediationLogic.isAlive($0.expiresAt) }
        var lines = [
            "Pulse - chat export",
            "Chat: \(title)",
            "Exported: \(formatter.string(from: Date()))",
            "Messages: \(messages.count)",
            "──────────────────────",
            "",
        ]
        for message in messages {
            let who = message.anon == true
                ? (message.anonAlias ?? "Anonymous")
                : (message.sender?.name ?? "Unknown")
            lines.append("[\(formatter.string(from: PulseFormat.date(message.createdAt) ?? Date()))] \(who): \(transcriptBody(message))")
        }
        return lines.joined(separator: "\n")
    }

    private static func transcriptBody(_ message: WireChatMessage) -> String {
        if message.deletedAt != nil { return "[message deleted]" }
        if message.viewOnce == true { return "[view-once message]" }
        let text = message.content.replacingOccurrences(of: "\\s+", with: " ", options: .regularExpression).trimmingCharacters(in: .whitespaces)
        if !text.isEmpty { return text }
        if message.imagePath != nil { return "[photo]" }
        if message.audioPath != nil {
            if let durationMs = message.durationMs, durationMs > 0 {
                return "[voice note - \(max(1, Int((durationMs / 1000).rounded())))s]"
            }
            return "[voice note]"
        }
        return "[message]"
    }

    private static func exportFileName(title: String) -> String {
        let slug = title.lowercased()
            .map { $0.isLetter || $0.isNumber ? $0 : "-" }
            .reduce(into: "") { $0.append($1) }
            .trimmingCharacters(in: CharacterSet(charactersIn: "-"))
        let day = DateFormatter()
        day.dateFormat = "yyyy-MM-dd"
        return "pulse-\(slug.isEmpty ? "chat" : String(slug.prefix(32)))-\(day.string(from: Date())).txt"
    }
}

// ─────────────────────────────────────────────────────────────
// Archived sub-page (spec §9)
// ─────────────────────────────────────────────────────────────

private struct ArchivedPageView: View {
    @ObservedObject var session: PulseSession
    let rows: [ChatRowModel]
    let loading: Bool
    let onPress: (ChatRowModel) -> Void
    let onLongPress: (ChatRowModel) -> Void
    let onPin: (ChatRowModel) -> Void
    let onArchive: (ChatRowModel) -> Void
    let onBack: () -> Void

    @State private var sheetTarget: SheetTarget?
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        ZStack(alignment: .top) {
            ScrollView {
                LazyVStack(spacing: 0) {
                    if loading && rows.isEmpty {
                        PulseConversationLoadingRows(count:3,title:"Loading archived chats")
                            .padding(.horizontal,12)
                    } else if rows.isEmpty {
                        archivedEmpty
                    } else {
                        ForEach(Array(rows.enumerated()), id: \.element.id) { index, row in
                            ConversationRow(
                                row: row,
                                viewerId: session.viewer?.id ?? "",
                                archivedContext: true,
                                entranceIndex: index,
                                selectMode: false,
                                selected: false,
                                onPress: { onPress(row) },
                                onLongPress: { sheetTarget = SheetTarget(conversation: row.conv) },
                                onPin: { onPin(row) },
                                onArchive: { onArchive(row) },
                            )
                        }
                    }
                    Color.clear.frame(height: 32)
                }
                .padding(.top, 8)
            }
        }
        .safeAreaInset(edge: .top, spacing: 0) { header }
        .seasonalSubpage()
        .sheet(item: $sheetTarget) { target in
            ChatActionSheet(
                conversation: target.conversation,
                session: session,
                onChanged: {},
            )
        }
    }

    private var header: some View {
        HStack(spacing: 8) {
            Button(action: onBack) {
                Image(systemName: "chevron.left")
                    .font(.system(size: 16, weight: .semibold))
                    .foregroundStyle(PulseTheme.textPrimary)
                    .frame(width: 44, height: 44)
                    .background(Circle().fill(PulseTheme.glassFill))
                    .overlay(Circle().strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1))
            }
            .buttonStyle(PulseButtonStyle())
            .accessibilityLabel("Back to chats")
            VStack(alignment: .leading, spacing: 1) {
                HStack(spacing: 8) {
                    Text("Archived")
                        .font(.system(size: 17, weight: .bold))
                        .foregroundStyle(PulseTheme.titleOnWash)
                    Text("\(rows.count)")
                        .font(.system(size: 10, weight: .bold))
                        .foregroundStyle(PulseTheme.emberGlowTop)
                        .padding(.horizontal, 6)
                        .frame(minWidth: 18, minHeight: 18)
                        .background(Capsule().fill(PulseTheme.emberGlowTop.opacity(0.14)))
                }
                Text("Muted here - a new message moves a chat back to your inbox")
                    .font(.system(size: 11))
                    .foregroundStyle(PulseTheme.textSecondary)
                    .lineLimit(2)
            }
            Spacer(minLength: 0)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial))
        .overlay(alignment: .bottom) {
            Rectangle().fill(PulseTheme.hairlinePanel).frame(height: 1)
        }
    }

    private var archivedEmpty: some View {
        VStack(spacing: 12) {
            Image(systemName: "archivebox")
                .font(.system(size: 26, weight: .light))
                .foregroundStyle(PulseTheme.emberGlowTop)
                .accessibilityHidden(true)
                .frame(width: 64, height: 64)
                .background(RoundedRectangle(cornerRadius: 24, style: .continuous).fill(PulseTheme.seasonalSurfaceMaterial(.ultraThinMaterial)))
            Text("No archived chats")
                .font(.system(size: 16, weight: .semibold))
                .foregroundStyle(PulseTheme.titleOnPanel)
            Text("Swipe left on a chat and tap Archive - it waits here. A new message brings it straight back to your inbox.")
                .font(.system(size: 13))
                .foregroundStyle(PulseTheme.textSecondary)
                .multilineTextAlignment(.center)
                .frame(maxWidth: 260)
        }
        .padding(.top, 90)
        .frame(maxWidth: .infinity)
    }
}

// ─────────────────────────────────────────────────────────────
// Chats state holder (UDF) - transport in PulseSession, this
// owns home list state + the 6s poll + search + multi-select.
// ─────────────────────────────────────────────────────────────
@MainActor
final class ChatsViewModel: ObservableObject {
    enum Phase: Equatable {
        case idle, loading, loaded, failed(String)
    }

    // list data
    @Published private(set) var summaries: [WireConversationSummary] = []
    @Published private(set) var phase: Phase = .idle
    /// Offline rehydration - cached rows published FIRST (before the network
    /// answers), replaced once live summaries arrive.
    @Published private(set) var cachedRows: [ChatRowModel] = []
    /// Local composer drafts - a non-empty local draft wins over myDraft.
    @Published private(set) var localDrafts: [String: String] = [:]

    // search
    @Published var searching = false
    @Published var searchFocused = false
    @Published var query = ""
    @Published private(set) var deferredQuery = ""
    @Published private(set) var serverHits: [WireSearchMessage]?
    @Published private(set) var serverTotal: Int?
    @Published private(set) var serverSearching = false
    @Published private(set) var searchHasOlder = false
    @Published private(set) var searchHasNewer = false
    private var searchCursor: String?
    private var searchNextCursor: String?
    private var searchPrevious: [String?] = []
    @Published private(set) var searchError: String?
    // R2-D ITEM 8 - spotlight recent searches (web spotlight.tsx parity):
    // last 5 queries, newest-first, surfaced while the query is empty.
    @Published private(set) var spotlightRecents: [String] = []
    private let recentsStore = PulseSpotlightRecents()

    // side queries (nil = unreachable → honest degradation)
    @Published private(set) var storyGroups: [WireStoryGroup] = []
    @Published private(set) var folders: [WireFolder]?
    @Published private(set) var mentionCount: Int?
    // R77 - PEOPLE search group (web spotlight.tsx People parity): the roster
    // rides the side-query leg once per session; nil = unavailable, and the
    // section simply never renders (no fake rows, no fake errors).
    @Published private(set) var directoryUsers: [WireUser]?
    private var mentionBadgeRefresh = PulseCoalescedRefresh()
    private var mentionBadgeTicket = UUID()
    private var mentionBadgeExpiryTask: Task<Void, Never>?
    private var mentionBadgeDeadline: Date?
    private var mentionBadgeRetry = Date.distantPast
    private var mentionBadgeActive = false

    // folder rail
    @Published var activeFolderId: String?
    @Published var entranceGeneration = 0

    // multi-select
    @Published private(set) var selectMode = false
    @Published private(set) var selection: Set<String> = []

    // overlays
    @Published var sheet: SheetTarget?
    @Published var archivedOpen = false
    // Wave 6 - discovery surfaces replace the honest stub toasts (F-SM-03 /
    // F-CH-01 / F-FD-01): mentions feed, channel directory, folder manager.
    @Published var mentionsOpen = false
    @Published var channelsOpen = false
    @Published var foldersManageOpen = false

    // pending flags
    @Published private(set) var selfCreating = false
    @Published private var confirmedSelf: WireConversationSummary?
    @Published private(set) var batchArchivePending = false
    @Published private(set) var batchMutePending = false
    @Published private(set) var batchReadPending = false

    /// Entrance stagger plays only on the first list render.
    var entranceOn = true

    private var pollTask: Task<Void, Never>?
    private var expiryTask: Task<Void, Never>?
    private var hasLoadedSummary = false
    private var inboxSnapshotFence = PulseInboxSnapshotFence()
    private var sideQueryTask: Task<Void, Never>?
    private var sideQueryGeneration = UUID()
    private var sideQueryOwner: UUID?
    private var folderReadGeneration: UInt64 = 0
    private var searchDebounceTask: Task<Void, Never>?
    private var searchMessageRevision: UInt64 = 0
    private var observing = false
    private var cancellables: Set<AnyCancellable> = []

    // ── derived rows ─────────────────────────────────────────

    func row(for conv: WireConversationSummary, session: PulseSession) -> ChatRowModel {
        let conv = conv.removingExpiredSummary()
        let viewerId = session.viewer?.id ?? ""
        let last = conv.lastMessage
        let other = conv.isGroup ? nil : conv.members.first(where: { $0.id != viewerId }) ?? conv.members.first
        let groupName = conv.name?.trimmingCharacters(in: .whitespaces).isEmpty == false
            ? conv.name!
            : conv.members.filter { $0.id != viewerId }.map(\.name).joined(separator: ", ")
        let displayName = conv.isGroup
            ? groupName
            // Cached rows carry no members - fall back to the stored title.
            : (other?.name ?? conv.name ?? "You")

        // Preview (web conversationPreview parity).
        var previewText = "No messages yet"
        var previewPrefix = ""
        var previewDeleted = false
        if let last {
            if last.deletedAt != nil {
                previewText = "message deleted"
                previewDeleted = true
            } else {
                let collapsed = (last.interactionPreview ?? last.content).replacingOccurrences(of: "\\s+", with: " ", options: .regularExpression)
                    .trimmingCharacters(in: .whitespaces)
                let isImage = last.imagePath != nil && collapsed.isEmpty
                let isAudio = !isImage && last.audioPath != nil && collapsed.isEmpty
                let isFile = !isImage && !isAudio && last.kind == "file" && last.filePath != nil
                previewText = isImage
                    ? "Photo"
                    : isAudio
                        ? "Voice message"
                        : isFile
                            ? "Document - \(last.fileName ?? "file")"
                            : collapsed
                if last.viewOnce == true { previewText = "View-once message" }
                let mine = last.isOutgoingFor(viewerId)
                let replyArrow = last.replyTo != nil ? "↩ " : ""
                if !previewText.isEmpty {
                    if last.integrationLabel != nil || last.anon == true {
                        previewPrefix = "\(replyArrow)\(last.displayAuthorName): "
                    } else if mine {
                        previewPrefix = "\(replyArrow)You: "
                    } else if conv.isGroup {
                        previewPrefix = "\(replyArrow)\(last.sender?.name ?? ""): "
                    } else {
                        previewPrefix = replyArrow
                    }
                }
            }
        }

        let draft = Self.draftPreview(local: localDrafts[conv.id], server: conv.myDraft)
        return ChatRowModel(
            conv: conv,
            id: conv.id,
            name: displayName,
            time: PulseFormat.listStamp(last?.createdAt ?? conv.updatedAt),
            previewText: previewText,
            previewPrefix: previewPrefix,
            previewDeleted: previewDeleted,
            draft: draft,
            unreadCount: conv.unreadCount ?? 0,
            manualUnread: conv.manualUnread,
            isGroup: conv.isGroup,
            dmName: other?.name,
            dmColor: other?.color,
            groupTitle: groupName.isEmpty ? "Group" : groupName,
            online: !conv.isGroup && other.map { session.onlineUserIds.contains($0.id) } == true,
            isPinned: conv.isPinned,
            isMuted: conv.isMutedNow,
            isArchived: !(conv.archivedAt ?? "").isEmpty,
            typing: !session.typers(in: conv.id, excluding: session.viewer?.id).isEmpty,
            streakCount: conv.myStreak?.count ?? 0,
            streakAtRisk: conv.deadStreak,
            streakLost: conv.lostStreak,
            photo: conv.isGroup ? conv.photo : (other?.avatar ?? conv.photo),
            memberCount: conv.members.count,
            isSelf: conv.isSelf == true,
        )
    }

    var rows: [ChatRowModel] {
        if !hasLoadedSummary && summaries.isEmpty && !cachedRows.isEmpty {
            return cachedRows
        }
        guard let session = observedSession else {
            return summaries.filter { $0.isSelf != true }.map { row(for: $0, session: PulseSession()) }
        }
        return summaries.filter { $0.isSelf != true }.map { row(for: $0, session: session) }
    }

    var activeRows: [ChatRowModel] { rows.filter { !$0.isArchived } }
    var archivedRows: [ChatRowModel] { rows.filter { $0.isArchived } }

    var filteredRows: [ChatRowModel] {
        let needle = query.trimmingCharacters(in: .whitespaces)
        guard !needle.isEmpty else { return rows }
        return rows.filter { $0.matches(query: needle) }
    }

    /// R77 - PEOPLE matches for the live query (name/@handle contains, 8 max).
    var peopleMatches: [WireUser] {
        let needle = query.trimmingCharacters(in: .whitespaces)
        guard !needle.isEmpty else { return [] }
        return (directoryUsers ?? []).filter { user in
            user.name.range(of: needle, options: [.caseInsensitive, .diacriticInsensitive]) != nil ||
                (user.username ?? "").range(of: needle, options: [.caseInsensitive, .diacriticInsensitive]) != nil
        }.prefix(8).map { $0 }
    }

    var folderFiltered: [ChatRowModel] {
        let active = activeRows
        switch prefsFilter {
        case .unread: return active.filter { $0.hasUnread }
        case .groups: return active.filter { $0.isGroup }
        default: return active
        }
    }

    var visibleRows: [ChatRowModel] {
        if let folderId = activeFolderId {
            let ids = Set(folders?.first(where: { $0.id == folderId })?.conversationIds ?? [])
            return folderFiltered.filter { ids.contains($0.id) }
        }
        return folderFiltered
    }

    var selfConv: WireConversationSummary? {
        guard let viewerId = observedSession?.viewer?.id else { return nil }
        let candidates = (confirmedSelf.map { [$0] } ?? []) + summaries + cachedRows.map(\.conv)
        return PulseConversationNavigation.selfConversation(in: candidates, viewerId: viewerId)
    }

    var unreadTotal: Int {
        activeRows.reduce(0) { $0 + max($1.unreadCount, $1.manualUnread ? 1 : 0) }
    }

    var archivedUnread: Int {
        archivedRows.reduce(0) { $0 + max($1.unreadCount, $1.manualUnread ? 1 : 0) }
    }

    var subscribedChannelCount: Int {
        rows.filter { $0.isGroup && ($0.conv.broadcastMode == true) }.count
    }

    var folderCounts: [String: Int] {
        guard let folders else { return [:] }
        let activeIds = Set(activeRows.map(\.id))
        var counts: [String: Int] = [:]
        for folder in folders {
            counts[folder.id] = (folder.conversationIds ?? []).filter { activeIds.contains($0) }.count
        }
        return counts
    }

    /// Filter preference lives on prefs (persisted, OBSERVED - the Wave 0 fix
    /// for the stale filter: chips re-filter the list without a tab remount).
    @Published private(set) var prefsFilter: PulsePrefs.ChatsFilter = .all

    private weak var observedSession: PulseSession?
    private weak var boundPrefs: PulsePrefs?
    private var storeBinding = false
    private var storeAttached = false

    /// Web `local ?? conv.myDraft` parity - the local draft wins when present.
    static func draftPreview(local: String?, server: String?) -> String? {
        if let local { return local.isEmpty ? nil : local }
        if let server, !server.isEmpty { return server }
        return nil
    }

    // ── lifecycle ────────────────────────────────────────────

    func start(session: PulseSession, prefs: PulsePrefs) {
        mentionBadgeActive = true
        invalidateMentionBadge(session: session)
        observedSession = session
        if conversationActionOwner != session.sessionGeneration { resetConversationActions(epoch: session.sessionGeneration) }
        if sideQueryOwner != session.sessionGeneration {
            sideQueryTask?.cancel(); sideQueryGeneration = UUID(); folderReadGeneration &+= 1
            sideQueryOwner = session.sessionGeneration
            storyGroups = []; folders = nil; mentionCount = nil
        }
        bind(prefs: prefs)
        observe(session: session)
        bindStore(session)
        reloadDrafts(session: session)
        expireInbox(session: session)
        if expiryTask == nil {
            expiryTask = Task { [weak self] in
                while !Task.isCancelled {
                    do { try await Task.sleep(nanoseconds: 1_000_000_000) } catch { return }
                    guard let self else { return }
                    self.expireInbox(session: session)
                }
            }
        }
        guard pollTask == nil else { return }
        guard session.viewer != nil else { return }
        Task { await refresh(session: session, force: summaries.isEmpty) }
        let sideEpoch = session.sessionGeneration
        sideQueryTask = Task { await loadSideQueries(session: session, epoch: sideEpoch) }
        pollTask = Task { [weak self] in
            // 6s REST poll while the home is visible (web refetchInterval).
            while !Task.isCancelled {
                try? await Task.sleep(nanoseconds: 6_000_000_000)
                guard !Task.isCancelled, let self else { return }
                guard session.isForeground, session.ready else { continue }
                await self.refreshQuiet(session: session)
            }
        }
    }

    func stop() {
        mentionBadgeActive = false
        mentionBadgeRefresh.cancel(); mentionBadgeExpiryTask?.cancel(); mentionBadgeExpiryTask = nil
        mentionBadgeTicket = UUID(); mentionBadgeDeadline = nil
        cancelSelfOpening()
        resetConversationActions(epoch: nil)
        sideQueryTask?.cancel(); sideQueryTask = nil; sideQueryGeneration = UUID(); folderReadGeneration &+= 1
        pollTask?.cancel()
        pollTask = nil
        expiryTask?.cancel()
        expiryTask = nil
    }

    private func expireInbox(session: PulseSession) {
        let now = Date()
        if mentionBadgeActive && session.isForeground && (mentionBadgeDeadline.map { $0 <= now } == true || mentionBadgeRetry <= now) {
            invalidateMentionBadge(session: session)
        }
        let liveStories = StoriesSessionModel.liveGroups(storyGroups, nowMs: Int64(now.timeIntervalSince1970 * 1000))
        if liveStories != storyGroups { storyGroups = liveStories }
        if let hits = serverHits {
            let visible = hits.filter { session.acceptsPrivateSearchHit($0, startedAt: searchMessageRevision, now: now) }
            if visible != hits { serverHits = visible; serverTotal = visible.count }
        }
        let next = summaries.map { $0.removingExpiredSummary(at: now) }
        if next != summaries { summaries = next }
        if cachedRows.contains(where: { $0.conv != $0.conv.removingExpiredSummary(at: now) }) {
            cachedRows = cachedRows.map { row(for: $0.conv.removingExpiredSummary(at: now), session: session) }
        }
        let unread = unreadTotal
        if session.dockUnreadCount != unread { session.dockUnreadCount = unread }
    }

    /// Wave 0 - bind the filter to the LIVE prefs object (the old code read a
    /// throwaway PulsePrefs() in start(), so chips never re-filtered the list).
    private func bind(prefs: PulsePrefs) {
        guard boundPrefs !== prefs else { return }
        boundPrefs = prefs
        prefsFilter = prefs.chatsFilter
        prefs.$chatsFilter
            .removeDuplicates()
            .sink { [weak self] filter in
                self?.prefsFilter = filter
            }
            .store(in: &cancellables)
    }

    /// Wave 0 - offline rehydration: publish cached conversations the moment
    /// the store exists (before the first network answer lands).
    private func bindStore(_ session: PulseSession) {
        guard !storeBinding else { return }
        storeBinding = true
        session.$store
            .compactMap { $0 }
            .receive(on: DispatchQueue.main)
            .sink { [weak self] store in
                self?.attachStore(store)
            }
            .store(in: &cancellables)
    }

    private func attachStore(_ store: PulseStore) {
        guard !storeAttached else { return }
        storeAttached = true
        store.observeConversations()
            .receive(on: DispatchQueue.main)
            // GRDB observation failure degrades to "no cached rows yet"; the
            // network answer below stays authoritative (summaries.isEmpty guard).
            .replaceError(with: [])
            .sink { [weak self] rows in
                guard let self, !self.hasLoadedSummary, self.summaries.isEmpty else { return }
                let session = self.observedSession ?? PulseSession()
                self.cachedRows = rows.map { row in
                    let summary = WireConversationSummary(cached: row)
                    return self.row(for: summary, session: session)
                }
            }
            .store(in: &cancellables)
    }

    private func reloadDrafts(session: PulseSession) {
        guard let store = session.store else { return }
        localDrafts = store.allDrafts(includingClears: true)
    }

    private func invalidateMentionBadge(session: PulseSession) {
        mentionBadgeExpiryTask?.cancel(); mentionBadgeExpiryTask = nil
        mentionBadgeTicket = UUID(); mentionCount = nil; mentionBadgeDeadline = nil
        mentionBadgeRetry = Date().addingTimeInterval(30)
        guard mentionBadgeActive, session.isForeground else { return }
        mentionBadgeRetry = .distantFuture
        mentionBadgeRefresh.request { [weak self, weak session] in
            guard let self, let session, self.mentionBadgeActive, session.isForeground else { return }
            let epoch = session.sessionGeneration, api = session.api, ticket = self.mentionBadgeTicket
            defer {
                if self.mentionBadgeTicket == ticket { self.mentionBadgeRetry = Date().addingTimeInterval(30) }
            }
            do {
                let snapshot = try await PulseMentionBadgeSnapshot.load { try await api.mentionPage(cursor: $0) }
                guard !Task.isCancelled, self.mentionBadgeActive, session.sessionGeneration == epoch, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken, self.mentionBadgeTicket == ticket else { return }
                self.mentionCount = snapshot.count; self.mentionBadgeDeadline = snapshot.expiresAt
                if let deadline = snapshot.expiresAt {
                    self.mentionBadgeExpiryTask = Task { [weak self, weak session] in
                        while !Task.isCancelled, Date() < deadline {
                            do { try await Task.sleep(nanoseconds: UInt64(max(0.001, min(1, deadline.timeIntervalSinceNow)) * 1_000_000_000)) } catch { return }
                        }
                        guard !Task.isCancelled, let self, let session, session.sessionGeneration == epoch, session.api.baseURL == api.baseURL, session.api.authToken == api.authToken, self.mentionBadgeTicket == ticket else { return }
                        self.invalidateMentionBadge(session: session)
                    }
                }
                self.mentionBadgeRetry = Date().addingTimeInterval(30)
            } catch { /* keep unknown, not a false zero; next hint/reconnect retries */ }
        }
    }

    private func observe(session: PulseSession) {
        guard !observing else { return }
        observing = true
        session.signals.sink { [weak self, weak session] signal in
            guard let self, let session else { return }
            switch signal {
            case .messageNew, .messageDeleted, .messageEnvelope, .conversationUpdated, .connectionState, .privateFeedsChanged:
                self.invalidateMentionBadge(session: session)
            default: break
            }
        }.store(in: &cancellables)
        session.$viewer.map { $0?.name }.removeDuplicates().sink { [weak self, weak session] _ in
            guard let session else { return }; self?.invalidateMentionBadge(session: session)
        }.store(in: &cancellables)
        session.$isForeground.removeDuplicates().sink { [weak self, weak session] foreground in
            guard let self, let session else { return }
            if !foreground { self.mentionBadgeRefresh.cancel() }
            self.invalidateMentionBadge(session: session)
        }.store(in: &cancellables)
        let inboxEpoch = session.sessionGeneration
        session.inboxSnapshots
            .sink { [weak self, weak session] rooms in
                guard let session, session.sessionGeneration == inboxEpoch else { return }
                self?.applyCanonicalInbox(rooms, session: session)
            }
            .store(in: &cancellables)
        session.signals
            .filter { signal in
                switch signal {
                case .messageNew, .messageDeleted, .messageReact, .messageRead: return true
                default: return false
                }
            }
            // The event is a mutation barrier now, not after the debounce or
            // when a replacement request happens to start/succeed.
            .handleEvents(receiveOutput: { [weak self] _ in self?.inboxSnapshotFence.invalidate() })
            .debounce(for: .milliseconds(500), scheduler: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self else { return }
                Task { await self.refreshQuiet(session: session) }
            }
            .store(in: &cancellables)

        session.$inboxRefreshTick
            .dropFirst()
            // The event is a mutation barrier now, not after the debounce or
            // when a replacement request happens to start/succeed.
            .handleEvents(receiveOutput: { [weak self] _ in self?.inboxSnapshotFence.invalidate() })
            .debounce(for: .milliseconds(250), scheduler: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self else { return }
                Task { await self.refreshQuiet(session: session) }
            }
            .store(in: &cancellables)

        // Wave 0 - the message:* envelope family + conversation:updated bump
        // the session's realtimeRefreshTick; the inbox re-fetches on it.
        session.$realtimeRefreshTick
            .dropFirst()
            // The event is a mutation barrier now, not after the debounce or
            // when a replacement request happens to start/succeed.
            .handleEvents(receiveOutput: { [weak self] _ in self?.inboxSnapshotFence.invalidate() })
            .debounce(for: .milliseconds(400), scheduler: DispatchQueue.main)
            .sink { [weak self] _ in
                guard let self else { return }
                Task { await self.refreshQuiet(session: session) }
            }
            .store(in: &cancellables)
    }

    private func applyCanonicalInbox(_ fresh: [WireConversationSummary], session: PulseSession) {
        hasLoadedSummary = true
        summaries = fresh.map { $0.removingExpiredSummary() }
        confirmedSelf = nil
        cachedRows = []
        phase = .loaded
        session.dockUnreadCount = unreadTotal
    }

    // ── refresh ──────────────────────────────────────────────

    private func inboxScopeCurrent(_ client: PulseAPIClient, session: PulseSession, epoch: UUID, store: PulseStore?) -> Bool {
        !Task.isCancelled && session.ownsSignedRoomRead(client, generation: epoch, store: store)
    }

    func refresh(session: PulseSession, force: Bool = false) async {
        let request = inboxSnapshotFence.begin(), epoch = session.sessionGeneration
        let client = session.api
        guard let store = session.store, inboxScopeCurrent(client, session: session, epoch: epoch, store: store) else { return }
        if force || summaries.isEmpty { phase = phase == .loaded ? phase : .loading }
        do {
            guard let rows = try await session.refreshCanonicalInbox(client: client, epoch: epoch, store: store,
                                                                      reuseRecent: !force),
                  inboxScopeCurrent(client, session: session, epoch: epoch, store: store),
                  inboxSnapshotFence.isCurrent(request) else { return }
            _ = inboxSnapshotFence.accept(request)
            // A reused canonical page has already been published; a newly
            // mounted consumer may not have received that earlier event.
            if !hasLoadedSummary { applyCanonicalInbox(rows, session: session) }
            entranceOn = false
        } catch {
            guard inboxScopeCurrent(client, session: session, epoch: epoch, store: store),
                  inboxSnapshotFence.isCurrent(request) else { return }
            if summaries.isEmpty { phase = .failed(Self.describe(error)) }
            else { session.toasts.show(Self.describe(error)) }
        }
    }

    func refreshQuiet(session: PulseSession) async {
        let request = inboxSnapshotFence.begin(), epoch = session.sessionGeneration
        let client = session.api
        guard let store = session.store, inboxScopeCurrent(client, session: session, epoch: epoch, store: store) else { return }
        do {
            guard let rows = try await session.refreshCanonicalInbox(client: client, epoch: epoch, store: store),
                  inboxScopeCurrent(client, session: session, epoch: epoch, store: store),
                  inboxSnapshotFence.isCurrent(request) else { return }
            _ = inboxSnapshotFence.accept(request)
            if !hasLoadedSummary { applyCanonicalInbox(rows, session: session) }
        } catch {
            guard inboxScopeCurrent(client, session: session, epoch: epoch, store: store),
                  inboxSnapshotFence.isCurrent(request) else { return }
            // Poll failures stay silent and never replace an existing snapshot.
        }
        reloadDrafts(session: session)
    }

    private func loadSideQueries(session: PulseSession, epoch: UUID) async {
        guard !Task.isCancelled, epoch == session.sessionGeneration else { return }
        let api = session.api, ticket = UUID()
        sideQueryGeneration = ticket
        func storyScopeCurrent() -> Bool {
            !Task.isCancelled && sideQueryGeneration == ticket && epoch == session.sessionGeneration &&
                api.userId == session.viewer?.id && api.baseURL == session.api.baseURL &&
                api.authToken?.isEmpty == false && api.authToken == session.api.authToken
        }
        do {
            let page = try await api.storySnapshot(isCurrent: storyScopeCurrent)
            guard storyScopeCurrent() else { return }
            storyGroups = StoriesSessionModel.liveGroups(page.groups ?? [], nowMs: Int64(Date().timeIntervalSince1970 * 1000))
        } catch {
            guard storyScopeCurrent() else { return }
            if StoriesSessionModel.discardsViewers(after: error) { storyGroups = [] }
        }
        guard !Task.isCancelled, epoch == session.sessionGeneration else { return }
        await reloadFolders(session: session)
        guard !Task.isCancelled, sideQueryGeneration == ticket, epoch == session.sessionGeneration else { return }
        if mentionBadgeRetry <= Date() { invalidateMentionBadge(session: session) }
        // R77 - the PEOPLE roster for the spotlight search group.
        guard !Task.isCancelled, sideQueryGeneration == ticket, epoch == session.sessionGeneration else { return }
        if directoryUsers == nil {
            do {
                let roster = try await api.users()
                guard !Task.isCancelled, sideQueryGeneration == ticket, epoch == session.sessionGeneration else { return }
                directoryUsers = roster.filter { $0.id != api.userId }
            } catch {
                // Keep nil - an unreachable directory never fakes a people row.
            }
        }
    }

    /// Wave 6 - refetch JUST the folder rail (folder-manager mutations call
    /// this through onChanged) and clear a dead selection honestly.
    func reloadFolders(session: PulseSession) async {
        let epoch = session.sessionGeneration, api = session.api
        folderReadGeneration &+= 1
        let ticket = folderReadGeneration
        do {
            let fresh = try await api.folderSnapshot()
            guard !Task.isCancelled, ticket == folderReadGeneration, epoch == session.sessionGeneration else { return }
            folders = fresh
            if let active = activeFolderId, !fresh.contains(where: { $0.id == active }) { activeFolderId = nil }
        } catch {
            guard !Task.isCancelled, ticket == folderReadGeneration, epoch == session.sessionGeneration else { return }
            if StoriesSessionModel.discardsViewers(after: error) { folders = nil; activeFolderId = nil }
        }
    }

    func selectFolder(_ id: String?) {
        withAnimation(.pulse(.pulseSoft, reduceMotion: PulseMotion.reduceMotion)) {
            activeFolderId = id
            entranceGeneration += 1
        }
    }

    // ── search ───────────────────────────────────────────────

    func searchTextChanged(_ value: String, session: PulseSession, resetPage: Bool = true) {
        if resetPage { searchCursor = nil; searchPrevious = [] }
        searchHasNewer = !searchPrevious.isEmpty
        searchHasOlder = false
        let cursor = searchCursor
        query = value
        searchDebounceTask?.cancel()
        serverHits = nil
        serverTotal = nil
        serverSearching = false
        searchError = nil
        let epoch = session.sessionGeneration, client = session.api, store = session.store
        let trimmed = value.trimmingCharacters(in: .whitespaces)
        guard session.ready, session.ownsSignedRoomRead(client, generation: epoch, store: store), !trimmed.isEmpty else {
            deferredQuery = ""
            serverHits = nil
            serverTotal = nil
            // R2-D ITEM 8 - back to the empty query: the recents rail shows.
            spotlightRecents = recentsStore.read()
            return
        }
        serverSearching = trimmed.count >= 2
        searchDebounceTask = Task { [weak self] in
            try? await Task.sleep(nanoseconds: 250_000_000)
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), let self else { return }
            self.deferredQuery = trimmed
            if trimmed.count >= 2 {
                self.serverSearching = true
                let watermark = session.messageRevision
                do {
                    let page = try await client.searchMessages(trimmed, cursor: cursor, requirePagination: true)
                    guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), self.query == value else { return }
                    self.searchMessageRevision = watermark
                    self.serverSearching = false
                    self.serverHits = page.messages?.filter { session.acceptsPrivateSearchHit($0, startedAt: watermark) }
                    self.serverTotal = self.serverHits?.count
                    self.searchNextCursor = page.nextCursor
                    self.searchHasOlder = page.hasMore == true
                } catch {
                    guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), self.query == value else { return }
                    self.serverSearching = false
                    self.searchError = (error as? PulseAPIClient.Failure)?.message ?? "Message search is unavailable. Local chat matches are still shown."
                }
            }
        }
    }

    func searchPage(older: Bool, session: PulseSession) {
        guard !serverSearching else { return }
        if older {
            guard let next = searchNextCursor, searchHasOlder else { return }
            searchPrevious.append(searchCursor); searchCursor = next
        } else {
            guard !searchPrevious.isEmpty else { return }
            searchCursor = searchPrevious.removeLast()
        }
        searchTextChanged(query, session: session, resetPage: false)
    }

    /// R2-D ITEM 8 - a query actually used (the user opened a chat or a
    /// message hit while it was active) becomes a recent (web pushRecent
    /// fires on the same activations).
    func noteQueryUsed() {
        let trimmed = query.trimmingCharacters(in: .whitespaces)
        guard searching, !trimmed.isEmpty else { return }
        recentsStore.push(trimmed)
        spotlightRecents = recentsStore.read()
    }

    /// R2-D ITEM 8 - web clearRecents parity (the footer "Clear recents").
    func clearSpotlightRecents() {
        recentsStore.clear()
        spotlightRecents = []
    }

    func closeSearch() {
        searchDebounceTask?.cancel()
        searching = false
        searchFocused = false
        query = ""
        deferredQuery = ""
        serverHits = nil
        serverTotal = nil
        serverSearching = false
        searchError = nil
    }

    /// R2-D ITEM 8 - reload the recents rail when entering search mode so
    /// it reflects every push since the last visit.
    func enterSearchMode() {
        searching = true
        spotlightRecents = recentsStore.read()
    }

    // ── multi-select ─────────────────────────────────────────

    private(set) var selectionEpoch = UUID()

    func acknowledgeBatchSelection(_ confirmed: Set<String>, epoch: UUID) {
        guard selectionEpoch == epoch else { return }
        selection.subtract(confirmed)
        if selection.isEmpty { selectMode = false }
    }

    func enterSelect(_ conversationId: String) {
        selectionEpoch = UUID()
        PulseHaptics.tap()
        selectMode = true
        selection = [conversationId]
    }

    func exitSelect() {
        selectionEpoch = UUID()
        selectMode = false
        selection = []
    }

    func toggleSelect(_ conversationId: String) {
        PulseHaptics.tap()
        if selection.contains(conversationId) {
            selection.remove(conversationId)
        } else {
            selection.insert(conversationId)
        }
        if selection.isEmpty { selectMode = false }
    }

    enum ConversationBatch: Equatable { case archive, mute, read }
    struct ConversationActionTicket {
        let id: UUID
        let epoch: UUID
        let ids: Set<String>
        let batch: ConversationBatch?
    }
    private var conversationActionOwner: UUID?
    private var conversationActions: [UUID: ConversationActionTicket] = [:]
    private var conversationActionTasks: [UUID: Task<Void, Never>] = [:]

    func resetConversationActions(epoch: UUID?) {
        guard conversationActionOwner != epoch || !conversationActions.isEmpty else { return }
        for task in conversationActionTasks.values { task.cancel() }
        conversationActionTasks = [:]; conversationActions = [:]; conversationActionOwner = epoch
        refreshBatchPending()
    }

    private func refreshBatchPending() {
        batchArchivePending = conversationActions.values.contains { $0.batch == .archive }
        batchMutePending = conversationActions.values.contains { $0.batch == .mute }
        batchReadPending = conversationActions.values.contains { $0.batch == .read }
    }

    func beginConversationActions(_ ids: Set<String>, epoch: UUID, batch: ConversationBatch? = nil) -> ConversationActionTicket? {
        if conversationActionOwner != epoch { resetConversationActions(epoch: epoch) }
        guard !ids.isEmpty, conversationActions.values.allSatisfy({ $0.ids.isDisjoint(with: ids) }) else { return nil }
        let ticket = ConversationActionTicket(id: UUID(), epoch: epoch, ids: ids, batch: batch)
        conversationActions[ticket.id] = ticket
        refreshBatchPending(); inboxSnapshotFence.invalidate()
        return ticket
    }

    func isConversationActionCurrent(_ ticket: ConversationActionTicket) -> Bool {
        conversationActionOwner == ticket.epoch && conversationActions[ticket.id] != nil
    }

    func finishConversationActions(_ ticket: ConversationActionTicket) {
        guard isConversationActionCurrent(ticket) else { return }
        conversationActions.removeValue(forKey: ticket.id)
        conversationActionTasks.removeValue(forKey: ticket.id)
        refreshBatchPending()
    }

    private func launchConversationAction(_ ticket: ConversationActionTicket, session: PulseSession,
                                          operation: @escaping @MainActor () async -> Void) {
        let client = session.api, store = session.store
        conversationActionTasks[ticket.id] = Task { @MainActor [weak self] in
            guard let self else { return }
            defer {
                let current = self.isConversationActionCurrent(ticket) && session.ownsSignedRoomRead(client, generation: ticket.epoch, store: store)
                self.finishConversationActions(ticket)
                if current && !Task.isCancelled { session.noteInboxChanged() }
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: ticket.epoch, store: store), self.isConversationActionCurrent(ticket) else { return }
            await operation()
        }
    }

    private func updateSummaries(_ transform: (WireConversationSummary) -> WireConversationSummary, ids: Set<String>) {
        inboxSnapshotFence.invalidate() // a pre-confirmation list response cannot undo this action
        summaries = summaries.map { ids.contains($0.id) ? transform($0) : $0 }
    }

    // ── single-row actions (confirmed, owner-bound) ──────────

    func togglePin(_ conv: WireConversationSummary, session: PulseSession) {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let ids: Set<String> = [conv.id]
        guard let ticket = beginConversationActions(ids, epoch: epoch) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            let wasPinned = conv.isPinned
            do {
                let baseline = summaries.first(where: { $0.id == conv.id })?.pinnedAt
                let receipt = try await client.setPinned(conversationId: conv.id, pinned: !wasPinned)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                if summaries.first(where: { $0.id == conv.id })?.pinnedAt == baseline {
                    updateSummaries({ $0.withPinnedAt(receipt.timestamp) }, ids: [conv.id])
                }
                session.toasts.show(wasPinned ? "Unpinned" : "Pinned to top")
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                session.toasts.show("Could not update the pin")
            }
        }
    }

    func setMuted(_ conv: WireConversationSummary, _ until: String?, session: PulseSession) {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let ids: Set<String> = [conv.id]
        guard let ticket = beginConversationActions(ids, epoch: epoch) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            do {
                let baseline = summaries.first(where: { $0.id == conv.id })?.mutedUntil
                let receipt = try await client.setMuted(conversationId: conv.id, until: until)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                if summaries.first(where: { $0.id == conv.id })?.mutedUntil == baseline {
                    updateSummaries({ $0.withMutedUntil(receipt.timestamp) }, ids: [conv.id])
                }
                if let until {
                    if until == "always" {
                        session.toasts.show("Muted - always")
                    } else {
                        if let stamp = receipt.date { session.toasts.show("Muted until \(PulseFormat.listStamp(stamp))") }
                    }
                } else {
                    session.toasts.show("Notifications unmuted")
                }
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                session.toasts.show("Could not update the mute")
            }
        }
    }

    func setArchived(_ conv: WireConversationSummary, _ archived: Bool, session: PulseSession) {
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let ids: Set<String> = [conv.id]
        guard let ticket = beginConversationActions(ids, epoch: epoch) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            do {
                let baseline = summaries.first(where: { $0.id == conv.id })?.archivedAt
                let receipt = try await client.archive(conversationId: conv.id, archived: archived)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                if summaries.first(where: { $0.id == conv.id })?.archivedAt == baseline {
                    updateSummaries({ $0.withArchived(receipt.timestamp) }, ids: [conv.id])
                }
                PulseHaptics.success()
                session.toasts.show(archived ? "Chat archived" : "Chat unarchived")
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                session.toasts.show("Could not update the archive")
            }
        }
    }

    func toggleMarkUnread(_ conv: WireConversationSummary, session: PulseSession) {
        let client = session.api, epoch = session.sessionGeneration
        let ids: Set<String> = [conv.id]
        guard let ticket = beginConversationActions(ids, epoch: epoch) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            defer { session.reconcileReadAction(conv.id, all: false, epoch: epoch) }
            let next = !conv.manualUnread
            do {
                try await client.markUnread(conversationId: conv.id, on: next)
                guard !Task.isCancelled, session.sessionGeneration == epoch, isConversationActionCurrent(ticket) else { return }
                // A committed command receipt can arrive after another device's
                // newer read/unread action. Never repaint its requested old flag.
                await refreshQuiet(session: session)
                guard !Task.isCancelled, session.sessionGeneration == epoch, isConversationActionCurrent(ticket) else { return }
                session.toasts.show("Read/unread change confirmed")
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch, isConversationActionCurrent(ticket) else { return }
                session.toasts.show("Could not update the unread flag")
            }
        }
    }

    // ── batch actions (spec §7.5) ────────────────────────────

    private var selectedConvs: [WireConversationSummary] {
        summaries.filter { selection.contains($0.id) }
    }

    func batchArchive(session: PulseSession) {
        let convs = selectedConvs
        guard !convs.isEmpty else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let selectionTicket = selectionEpoch
        let actionIDs = Set(convs.map(\.id))
        guard let ticket = beginConversationActions(actionIDs, epoch: epoch, batch: .archive) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            var archived = 0
            for conv in convs {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                // Same PATCH /archive the sheet + swipe chips use.
                let baseline = summaries.first(where: { $0.id == conv.id })?.archivedAt
                if let receipt = try? await client.archive(conversationId: conv.id, archived: true) {
                    guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                    if summaries.first(where: { $0.id == conv.id })?.archivedAt == baseline {
                        updateSummaries({ $0.withArchived(receipt.timestamp) }, ids: [conv.id])
                    }
                    archived += 1
                    acknowledgeBatchSelection([conv.id], epoch: selectionTicket)
                }
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
            if archived == convs.count {
                PulseHaptics.success()
                session.toasts.show("Archived \(archived) chat\(archived == 1 ? "" : "s")")
            } else {
                session.toasts.show("Archived \(archived) of \(convs.count) chats. \(convs.count - archived) changes could not be confirmed.")
            }
        }
    }

    func batchMute8h(session: PulseSession) {
        let convs = selectedConvs
        guard !convs.isEmpty else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let selectionTicket = selectionEpoch
        let actionIDs = Set(convs.map(\.id))
        guard let ticket = beginConversationActions(actionIDs, epoch: epoch, batch: .mute) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        launchConversationAction(ticket, session: session) { [self] in
            var muted = 0
            for conv in convs {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                let baseline = summaries.first(where: { $0.id == conv.id })?.mutedUntil
                if let receipt = try? await client.setMuted(conversationId: conv.id, until: "8h") {
                    guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                    if summaries.first(where: { $0.id == conv.id })?.mutedUntil == baseline {
                        updateSummaries({ $0.withMutedUntil(receipt.timestamp) }, ids: [conv.id])
                    }
                    muted += 1
                    acknowledgeBatchSelection([conv.id], epoch: selectionTicket)
                }
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
            if muted > 0 {
                PulseHaptics.success()
                session.toasts.show(muted == convs.count ? "Muted \(muted) chats for 8 hours" :
                    "Muted \(muted) of \(convs.count) chats. \(convs.count - muted) changes could not be confirmed.")
            } else {
                session.toasts.show("Could not mute the selected chats")
            }
        }
    }

    func batchMarkRead(session: PulseSession) {
        let convs = selectedConvs
        guard !convs.isEmpty else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let selectionTicket = selectionEpoch
        let actionIDs = Set(convs.map(\.id))
        guard let ticket = beginConversationActions(actionIDs, epoch: epoch, batch: .read) else {
            session.toasts.show("This chat is still updating. Please wait.")
            return
        }
        let shareReceipt = session.mayShareOutgoingReadReceipt
        launchConversationAction(ticket, session: session) { [self] in
            var read = 0
            var failed = 0
            for conv in convs {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                // Reconcile each attempted room, including a lost ACK/cancellation.
                defer {
                    if session.ownsSignedRoomRead(client, generation: epoch, store: store) {
                        session.reconcileReadAction(conv.id, all: true, epoch: epoch)
                    }
                }
                // Explicit mark-all; acceptance must not erase arrivals during the request.
                if (try? await client.markRead(conversationId: conv.id,
                    privateRead: !shareReceipt || !session.mayShareOutgoingReadReceipt)) != nil {
                    guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
                    acknowledgeBatchSelection([conv.id], epoch: selectionTicket)
                    read += 1
                } else {
                    failed += 1
                }
            }
            guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store), isConversationActionCurrent(ticket) else { return }
            if read > 0 {
                PulseHaptics.success()
                session.toasts.show("\(read) chat\(read == 1 ? "" : "s") marked as read")
            }
            if failed > 0 {
                session.toasts.show("\(failed) chat\(failed == 1 ? "" : "s") could not be marked read - try again")
            }
        }
    }

    // ── Note to Self ─────────────────────────────────────────

    private var selfOpeningGate = PulseMutationGate()
    private var selfOpeningOwner: UUID?
    private var selfOpeningTask: Task<Void, Never>?

    func cancelSelfOpening() {
        selfOpeningGate.cancel()
        selfOpeningTask?.cancel(); selfOpeningTask = nil
        selfCreating = false
    }

    func beginSelfOpening(epoch: UUID, owner: String) -> PulseMutationGate.Request? {
        if selfOpeningOwner != epoch { cancelSelfOpening(); selfOpeningOwner = epoch }
        guard !owner.isEmpty, let ticket = selfOpeningGate.begin(owner: epoch, resource: owner) else { return nil }
        selfCreating = true
        return ticket
    }

    func finishSelfOpening(_ ticket: PulseMutationGate.Request) {
        if selfOpeningGate.finish(ticket) { selfCreating = false; selfOpeningTask = nil }
    }

    func pressSelf(session: PulseSession, onOpened: @escaping (WireConversationSummary) -> Void) {
        guard let viewer = session.viewer else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard let ticket = beginSelfOpening(epoch: epoch, owner: viewer.id) else { return }
        let cached = selfConv.map { [$0] } ?? []
        session.noteRoomNavigationIntent()
        let navigation = session.roomNavigationGeneration
        PulseHaptics.tap()
        selfOpeningTask = Task { @MainActor in
            @MainActor func owns() -> Bool {
                !Task.isCancelled && session.sessionGeneration == epoch && session.roomNavigationGeneration == navigation &&
                    session.viewer?.id == client.userId && session.api.baseURL == client.baseURL &&
                    session.api.authToken == client.authToken && client.authToken?.isEmpty == false &&
                    selfOpeningGate.isCurrent(ticket, owner: epoch, resource: viewer.id)
            }
            defer { finishSelfOpening(ticket) }
            guard owns() else { return }
            do {
                let conv = try await PulseConversationNavigation.openSelf(viewerId: viewer.id, cached: cached) {
                    try await client.createSelfChat()
                }
                guard owns() else { return }
                inboxSnapshotFence.invalidate()
                confirmedSelf = conv
                sheet = nil
                try? store?.upsert(conversations: [conv.toDomain()])
                session.noteInboxChanged()
                // Release our claim before navigation tears down the inbox.
                finishSelfOpening(ticket)
                onOpened(conv)
            } catch {
                guard owns() else { return }
                session.toasts.show("Could not open Note to Self. Reconnect and try again.")
            }
        }
    }

    static func describe(_ error: Error) -> String {
        if let failure = error as? PulseAPIClient.Failure, let message = failure.message, !message.isEmpty {
            return message
        }
        return "The gateway is unreachable."
    }
}

// ─────────────────────────────────────────────────────────────
// Transitions
// ─────────────────────────────────────────────────────────────

extension AnyTransition {
    /// Folder change replays the list - opacity + 10pt rise, soft spring.
    static var folderReplay: AnyTransition {
        .asymmetric(
            insertion: .opacity.combined(with: .offset(y: 10)),
            removal: .opacity,
        )
    }
}

// ─────────────────────────────────────────────────────────────
// R77 - Join with code (manual entry)
// ─────────────────────────────────────────────────────────────

/// Identifiable wrapper so `.sheet(item:)` can present the invite preview
/// for a typed code (same sheet the pulse://invite deep link hosts).
private struct JoinCodePayload: Identifiable {
    let code: String
    var id: String { code }
}

/// Web chats-tab.tsx:2179-2215 verbatim conversion: title, copy, the
/// centered uppercase code field (ABCD1234 placeholder, auto-uppercase),
/// Cancel / Join group with the 4-char minimum gate. Submitting hands the
/// code to the REAL JoinInviteSheet - never a fake join.
private struct JoinCodeEntrySheet: View {
    var onPreview: (String) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var code = ""
    @FocusState private var fieldFocused: Bool

    private var trimmed: String { code.trimmingCharacters(in: .whitespacesAndNewlines) }

    var body: some View {
        VStack(spacing: 6) {
            Text("Join with code")
                .font(.system(size: 15, weight: .semibold))
                .foregroundStyle(PulseTheme.titleOnPanel)
                .padding(.top, 10)
            Text("Enter the group invite code you were given and jump straight in.")
                .font(.system(size: 12.5))
                .foregroundStyle(PulseTheme.textSecondary)
                .multilineTextAlignment(.center)
                .frame(maxWidth: 300)
            TextField("ABCD1234", text: $code)
                .textFieldStyle(.plain)
                .textInputAutocapitalization(.characters)
                .autocorrectionDisabled()
                .focused($fieldFocused)
                .font(.system(size: 15, weight: .semibold))
                .tracking(3)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 14)
                .frame(height: 46)
                .background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 14, style: .continuous))
                .overlay(
                    RoundedRectangle(cornerRadius: 14, style: .continuous)
                        .strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1)
                )
                .onChange(of: code) { _, next in
                    // Web: e.target.value.toUpperCase() as the user types.
                    let upper = next.uppercased()
                    if upper != next { code = upper }
                }
                .onSubmit { submit() }
                .accessibilityLabel("Invite code")
                .padding(.top, 14)
            if !trimmed.isEmpty && trimmed.count < 4 {
                Text("Enter the invite code you were given")
                    .font(.system(size: 11.5))
                    .foregroundStyle(PulseTheme.textSecondary)
            }
            HStack(spacing: 10) {
                Button {
                    dismiss()
                } label: {
                    Text("Cancel")
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(PulseTheme.textSecondary)
                        .frame(maxWidth: .infinity, minHeight: 40)
                        .background(
                            RoundedRectangle(cornerRadius: 12).strokeBorder(PulseTheme.hairlineStrong, lineWidth: 1)
                        )
                }
                .buttonStyle(PulseButtonStyle())
                Button {
                    submit()
                } label: {
                    Text("Join group")
                        .font(.system(size: 13, weight: .bold))
                        .foregroundStyle(.white)
                        .frame(maxWidth: .infinity, minHeight: 40)
                        .background(RoundedRectangle(cornerRadius: 12).fill(PulseTheme.emerald600))
                }
                .buttonStyle(PulseButtonStyle())
                .disabled(trimmed.count < 4)
            }
            .padding(.top, 16)
        }
        .padding(.horizontal, 20)
        .padding(.bottom, 14)
        .presentationDetents([.medium])
        .presentationDragIndicator(.visible)
        .onAppear {
            // Web: autoFocus on dialog open.
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) { fieldFocused = true }
        }
    }

    private func submit() {
        let value = trimmed.uppercased()
        guard value.count >= 4 else { return }
        onPreview(value)
    }
}
