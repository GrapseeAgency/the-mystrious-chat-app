import SwiftUI
import UIKit
import Combine
import PhotosUI
import UniformTypeIdentifiers
import CoreLocation

// R59 - NATIVE MIRROR (iOS SwiftUI). The web artboard - home, profile, dock,
// room bubble language - redrawn natively with the EXACT palette and geometry
// the web renders (globals.css R54 ARTBOARD EMBER + reference measurements).
// Data rides the REAL PulseAPIClient (gateway REST), zero mock rows.
// R105 - the gate is REAL: the "ui.mirrorAudit" UserDefaults flag (Settings >
// Appearance "Artboard preview") now mounts this shell from RootView, and
// Profile > Settings > "Exit artboard preview" flips it back off.
// R106 - no dead taps: the home FAB opens the real New chat sheet, the header
// camera answers honestly, and every profile surface that promises an action
// performs it (Copy account ID, Sign out with confirmation, Edit profile via
// the real editor, Share via the native share sheet, the cover kebab menu).

enum MirrorArt {
    static var bg: Color { season(fallback: Color(red: 0x0D/255.0, green: 0x09/255.0, blue: 0x06/255.0), cherry: "#15121D", birch: "#121A20") }
    static var sceneTop: Color { season(fallback: Color(red: 0x2B/255.0, green: 0x1C/255.0, blue: 0x10/255.0), cherry: "#2A2032", birch: "#263738") }
    static var sceneMid: Color { season(fallback: Color(red: 0x15/255.0, green: 0x0D/255.0, blue: 0x07/255.0), cherry: "#221928", birch: "#1A292B") }
    static var text: Color { season(fallback: Color(red: 0xF5/255.0, green: 0xEF/255.0, blue: 0xE8/255.0), cherry: "#F8EFF6", birch: "#ECF5F1") }
    static var textSoft: Color { season(fallback: Color(red: 0xCB/255.0, green: 0xC0/255.0, blue: 0xB4/255.0), cherry: "#E5D9E5", birch: "#D1E1DB") }
    static var dim: Color { season(fallback: Color(red: 0x9B/255.0, green: 0x8C/255.0, blue: 0x7B/255.0), cherry: "#B9A7B6", birch: "#A1B7B2") }
    static var faint: Color { season(fallback: PulseUiThemeColor(hex: "#AA9684").color, cherry: "#AA96A6", birch: "#8DA8A1") }
    static let hairline = Color.white.opacity(0.08)
    static var controlField: Color {
        PulseTheme.activeUiTheme.seasonalAppearance == nil
            ? glass7
            : season(fallback: PulseUiThemeColor(hex: "#2A2019").color, cherry: "#36293B", birch: "#2B3B3C")
    }
    static var controlRim: Color {
        PulseTheme.activeUiTheme.seasonalAppearance == nil ? hairline : accent2.opacity(0.24)
    }
    static var controlAccent: Color {
        PulseTheme.activeUiTheme.seasonalAppearance == nil ? accent : accent2
    }

    static let chip = Color.white.opacity(0.06)
    static let chipActive = Color.white.opacity(0.16)
    static var panel: Color { season(fallback: Color(red: 24/255.0, green: 18/255.0, blue: 13/255.0).opacity(0.66), cherry: "#211824", birch: "#172425").opacity(seasonal ? 0.86 : 1) }
    static var bubbleOut: Color { season(fallback: Color(red: 0xF2/255.0, green: 0xEB/255.0, blue: 0xDF/255.0), cherry: "#F6E8F1", birch: "#E4F1EA") }
    static let onBubbleOut = Color(red: 0x20/255.0, green: 0x15/255.0, blue: 0x0C/255.0)
    static var bubbleIn: Color { season(fallback: Color(red: 0x29/255.0, green: 0x1F/255.0, blue: 0x16/255.0), cherry: "#322438", birch: "#243535") }
    static let inkSoft = Color(red: 0x20/255.0, green: 0x15/255.0, blue: 0x0C/255.0).opacity(0.66)
    static let inkFaint = Color(red: 0x20/255.0, green: 0x15/255.0, blue: 0x0C/255.0).opacity(0.48)
    static let glass7 = Color.white.opacity(0.07)
    static var accent: Color { season(fallback: Color(red: 0xFF/255.0, green: 0x7A/255.0, blue: 0x3D/255.0), cherry: "#C792BB", birch: "#9EB5C5") }
    static var accent2: Color { season(fallback: Color(red: 0xFF/255.0, green: 0xB8/255.0, blue: 0x6B/255.0), cherry: "#F2AAC8", birch: "#B7D6C6") }
    static let red = Color(red: 0xFF/255.0, green: 0x45/255.0, blue: 0x3A/255.0)
    static let presenceOnline = Color(red: 0x22/255.0, green: 0xC5/255.0, blue: 0x5E/255.0)
    static let presenceOffline = Color(red: 0x52/255.0, green: 0x52/255.0, blue: 0x5B/255.0)
    static let sealAmber = Color(red: 0xC9/255.0, green: 0x76/255.0, blue: 0x2B/255.0)
    static var gapInk: Color { season(fallback: Color(red: 0x1E/255.0, green: 0x16/255.0, blue: 0x10/255.0), cherry: "#211824", birch: "#172425") }
    static var pillInk: Color { season(fallback: Color(red: 0x24/255.0, green: 0x13/255.0, blue: 0x04/255.0), cherry: "#26182A", birch: "#122321") }
    static var ridgeFloor: Color { season(fallback: Color(red: 0x19/255.0, green: 0x10/255.0, blue: 0x09/255.0), cherry: "#15121D", birch: "#121A20") }
    static let starAmber = Color(red: 0xE5/255.0, green: 0xA3/255.0, blue: 0x3C/255.0)
    static var fabGradient: LinearGradient {
        LinearGradient(colors: seasonal ? [fabTop, fabDeep] : [fabTop, accent, fabDeep],
                       startPoint: .topLeading, endPoint: .bottomTrailing)
    }
    static var fabTop: Color { season(fallback: Color(red: 0xF0/255.0, green: 0xA3/255.0, blue: 0x5C/255.0), cherry: "#A74877", birch: "#4B7668") }
    static var fabDeep: Color { season(fallback: Color(red: 0xD9/255.0, green: 0x5F/255.0, blue: 0x22/255.0), cherry: "#773660", birch: "#35576A") }
    static let badgeTop = Color(red: 0xF4/255.0, green: 0x3F/255.0, blue: 0x5E/255.0)
    static let badgeDeep = Color(red: 0xEF/255.0, green: 0x44/255.0, blue: 0x44/255.0)

    private static var seasonal: Bool {
        PulseTheme.activeUiTheme.isSeasonalVariant
    }

    private static func season(fallback: Color, cherry: String, birch: String) -> Color {
        switch PulseTheme.activeUiTheme {
        case .sakura: return PulseUiThemeColor(hex: cherry).color
        case .birch: return PulseUiThemeColor(hex: birch).color
        case .winter: return PulseTheme.winterChrome(from: birch)
        default: return fallback
        }
    }

    static func avatarGradient(_ color: String?) -> [Color] {
        switch color {
        case "rose": return [Color(red: 0xFB/255, green: 0x71/255, blue: 0x85/255), Color(red: 0xE1/255, green: 0x1D/255, blue: 0x48/255)]
        case "amber": return [Color(red: 0xFB/255, green: 0xBF/255, blue: 0x24/255), Color(red: 0xD9/255, green: 0x77/255, blue: 0x06/255)]
        case "violet": return [Color(red: 0xA7/255, green: 0x8B/255, blue: 0xFA/255), Color(red: 0x7C/255, green: 0x3A/255, blue: 0xED/255)]
        case "teal": return [Color(red: 0x2D/255, green: 0xD4/255, blue: 0xBF/255), Color(red: 0x0D/255, green: 0x94/255, blue: 0x88/255)]
        case "orange": return [Color(red: 0xFB/255, green: 0x92/255, blue: 0x3C/255), Color(red: 0xEA/255, green: 0x58/255, blue: 0x0C/255)]
        case "pink": return [Color(red: 0xF4/255, green: 0x72/255, blue: 0xB6/255), Color(red: 0xDB/255, green: 0x27/255, blue: 0x77/255)]
        case "cyan": return [Color(red: 0x22/255, green: 0xD3/255, blue: 0xEE/255), Color(red: 0x08/255, green: 0x91/255, blue: 0xB2/255)]
        default: return [Color(red: 0x34/255, green: 0xD3/255, blue: 0x99/255), Color(red: 0x05/255, green: 0x96/255, blue: 0x69/255)]
        }
    }

    static func initials(_ name: String) -> String { PulseFormat.initials(of:name) }
}

/// The /api/users/{id} profile row the mirror renders (tolerant subset).
public struct MirrorProfileRow: Codable, Sendable {
    public let id: String
    public let name: String?
    public let avatar: String?
    public let username: String?
    public let about: String?
    public let color: String?
    public let coverImage: String?
    public let statusText: String?
    public let createdAt: String?
}

extension MirrorProfileRow {
    static func fetch(using client: PulseAPIClient) async throws -> MirrorProfileRow {
        let user = try await client.user(client.userId)
        guard user.id == client.userId else {
            throw PulseAPIClient.Failure(kind: .server, message: "Profile response did not match this account.")
        }
        return MirrorProfileRow(id: user.id, name: user.name, avatar: user.avatar, username: user.username,
            about: user.about, color: user.color, coverImage: user.coverImage,
            statusText: user.statusText, createdAt: user.createdAt)
    }
}

@MainActor
final class MirrorViewModel: ObservableObject {
    enum HomeInboxAvailability: Equatable { case awaiting, confirmed, unavailable }
    @Published private(set) var homeInboxAvailability: HomeInboxAvailability = .awaiting
    @Published private(set) var homeRetryPending = false
    // A later signed, committed snapshot outranks any older network error.
    private var inboxProofRevision: UInt64 = 0
    @Published var rows: [MirrorRow] = []
    @Published var archivedRows: [MirrorRow] = []
    @Published var profile: MirrorProfileRow?
    @Published var stats: WireUserStats?
    private var statsNextRead: Date = .distantPast
    private var statsSession: UUID?
    @Published var coins: Int?

    private weak var badgeSession: PulseSession?
    var totalUnread: Int { rows.reduce(0) { $0 + max($1.unread, $1.manualUnread ? 1 : 0) } }

    struct MirrorRow: Identifiable, Hashable {
        let id: String
        let title: String
        let color: String?
        let isGroup: Bool
        let preview: String
        let time: String
        let unread: Int
        let online: Bool
        let pinned: Bool
        let muted: Bool
        let subtitle: String
        // R64 - web row affordances
        var isArchived: Bool = false
        var manualUnread: Bool = false
        var streak: Int = 0
        var draft: String? = nil
        var verificationBadge: WireVerificationBadge? = nil
        var groupPhoto: String? = nil
        var avatarPath: String? = nil
        var avatarSubject: String? = nil
        var isSelf = false
        var isDirectChat: Bool { !isGroup && !isSelf }
    }

    private var timer: Timer?
    private var expiryTimer: Timer?
    private var inbox: [WireConversationSummary] = []
    private weak var store: PulseStore?
    private var refreshRevision: UInt64 = 0
    private var inboxRequestID: UUID?
    private var inboxRefreshQueued = false
    private var inboxSnapshots: AnyCancellable?
    private var inboxInvalidations: AnyCancellable?
    private var inboxRetirements: AnyCancellable?
    private var client: PulseAPIClient?


    /// One conversation summary -> the home row (web chats-row mapping).
    static func buildRow(summary: WireConversationSummary, viewerId: String) -> MirrorRow {
        let summary = summary.removingExpiredSummary()
        let other = summary.members.first { $0.id != viewerId }
        let last = summary.lastMessage
        let deleted = last?.deletedAt != nil
        let raw: String
        if deleted {
            raw = "Message deleted"
        } else if last?.viewOnce == true {
            raw = "View-once message"
        } else if last?.imagePath != nil {
            raw = "Photo"
        } else {
            raw = last?.interactionPreview ?? last?.content ?? "No messages yet"
        }
        let mine = last?.isOutgoingFor(viewerId) == true
        let authorPrefix: String
        if let last, last.integrationLabel != nil || last.anon == true {
            authorPrefix = last.displayAuthorName + ": "
        } else if mine {
            authorPrefix = "You: "
        } else if summary.isGroup && last != nil {
            authorPrefix = (last?.sender?.name ?? "") + ": "
        } else {
            authorPrefix = ""
        }
        return MirrorRow(
            id: summary.id,
            title: summary.name ?? (other?.name ?? "Chat"),
            color: other?.color,
            isGroup: summary.isGroup,
            preview: authorPrefix + raw,
            time: MirrorRowTime.short(summary.updatedAt ?? last?.createdAt),
            unread: summary.unreadCount ?? 0,
            online: false,
            pinned: summary.pinnedAt != nil,
            muted: summary.isMutedNow,
            subtitle: summary.isGroup
                ? summary.members.map { $0.name }.filter { !$0.isEmpty }.joined(separator: ", ")
                : "",
            isArchived: summary.isArchived,
            manualUnread: summary.manualUnread,
            streak: summary.myStreak?.count ?? 0,
            draft: (summary.myDraft ?? "").isEmpty ? nil : summary.myDraft,
            verificationBadge: summary.isGroup ? nil : other?.verificationBadge,
            groupPhoto: summary.isGroup && summary.id.hasPrefix("g_") ? summary.photo : nil,
            avatarPath: summary.isGroup || summary.isSelf == true ? nil : other?.avatar,
            avatarSubject: summary.isGroup || summary.isSelf == true ? nil : other?.id,
            isSelf: summary.isSelf == true
        )
    }

    func start(session: PulseSession) {
        stop()
        badgeSession = session
        if statsSession != session.sessionGeneration || client?.userId != session.api.userId ||
            client?.baseURL != session.api.baseURL || client?.authToken != session.api.authToken || store !== session.store {
            inbox = []; rows = []; archivedRows = []
            profile = nil; stats = nil; coins = nil
            statsNextRead = .distantPast
        }
        statsSession = session.sessionGeneration
        client = session.api
        store = session.store
        let inboxEpoch = session.sessionGeneration, viewerId = session.api.userId
        inboxSnapshots = session.inboxSnapshots.sink { [weak self, weak session] rooms in
            guard let self, let session, let client = self.client, let store = self.store,
                  session.ownsSignedRoomRead(client, generation: inboxEpoch, store: store) else { return }
            self.acceptCanonicalInbox(rooms, viewerId: viewerId)
        }
        inboxInvalidations = Publishers.Merge(session.$inboxRefreshTick.dropFirst(), session.$realtimeRefreshTick.dropFirst())
            .sink { [weak self, weak session] _ in
                guard let self, let session, session.sessionGeneration == inboxEpoch else { return }
                self.refreshRevision &+= 1
                // refresh() coalesces a trailing request; ordinary timer polls
                // still cannot repeatedly invalidate an in-flight request.
                self.refresh()
            }
        inboxRetirements = session.retiredDmEvents.sink { [weak self, weak session] room in
            guard let self, let session, let client = self.client, let store = self.store,
                  session.ownsSignedRoomRead(client, generation: inboxEpoch, store: store) else { return }
            // Do not retain a deleted room or its preview while the inbox waits
            // for a network snapshot. The store already confirmed the receipt.
            self.inbox.removeAll { $0.id == room }
            self.projectInbox(viewerId: viewerId)
        }
        inbox = ((try? store?.cachedConversations()) ?? []).map { WireConversationSummary(cached: $0) }
        projectInbox()
        expiryTimer?.invalidate()
        expiryTimer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { [weak self] _ in
            Task { @MainActor in self?.projectInbox() }
        }
        timer?.invalidate()
        refresh()
        timer = Timer.scheduledTimer(withTimeInterval: 5, repeats: true) { [weak self] _ in
            Task { @MainActor in
                guard let self, self.inboxRequestID == nil else { return }
                self.refresh()
            }
        }
    }

    func stop() {
        inboxSnapshots?.cancel(); inboxSnapshots = nil
        inboxInvalidations?.cancel(); inboxInvalidations = nil
        inboxRetirements?.cancel(); inboxRetirements = nil
        timer?.invalidate(); timer = nil
        expiryTimer?.invalidate(); expiryTimer = nil
        refreshRevision &+= 1
        inboxRequestID = nil; inboxRefreshQueued = false
        homeRetryPending = false; homeInboxAvailability = .awaiting
        inboxProofRevision &+= 1
    }

    private func acceptCanonicalInbox(_ rooms: [WireConversationSummary], viewerId: String) {
        // This callback only receives the signed store's committed server snapshot, not the cache seed.
        inboxProofRevision &+= 1
        if homeInboxAvailability != .confirmed { homeInboxAvailability = .confirmed }
        inbox = rooms
        projectInbox(viewerId: viewerId)
    }

    private func projectInbox(viewerId: String? = nil) {
        guard let viewerId = viewerId ?? client?.userId else { return }
        inbox = inbox.map { $0.removingExpiredSummary() }
        let built = inbox.filter { $0.isSelf != true }.map { Self.buildRow(summary: $0, viewerId: viewerId) }
        let active = built.filter { !$0.isArchived }, archived = built.filter { $0.isArchived }
        let changed = rows != active || archivedRows != archived
        if rows != active { rows = active }
        if archivedRows != archived { archivedRows = archived }
        if let client, let session = badgeSession, let statsSession, let store,
           session.ownsSignedRoomRead(client, generation: statsSession, store: store),
           (changed || session.dockUnreadCount != totalUnread) { session.dockUnreadCount = totalUnread }
    }

    func cachedDirectConversation(viewerId: String, peerId: String) -> WireConversationSummary? {
        guard client?.userId == viewerId else { return nil }
        return PulseConversationNavigation.directConversation(in: inbox, viewerId: viewerId, peerId: peerId)
    }

    func acceptCreatedConversation(_ conversation: WireConversationSummary, viewerId: String) {
        guard client?.userId == viewerId else { return }
        refreshRevision &+= 1
        inbox.removeAll { $0.id == conversation.id }
        inbox.insert(conversation, at: 0)
        projectInbox()
        try? store?.upsert(conversations: [conversation.toDomain()])
    }

    func retryHomeInbox() {
        guard homeInboxAvailability == .unavailable, !homeRetryPending,
              badgeSession?.isForeground == true else { return }
        // Explicit chat retry never starts an unrelated profile/stats refresh.
        if inboxRequestID != nil { homeRetryPending = true; return }
        refresh(inboxOnly: true)
    }

    func refresh(inboxOnly: Bool = false) {
        guard let session = badgeSession, session.ready, session.isForeground, session.store != nil,
              session.api.authToken?.isEmpty == false else { return }
        guard let client, let store, let statsEpoch = statsSession,
              session.ownsSignedRoomRead(client, generation: statsEpoch, store: store) else {
            // A same-account credential replacement need not remount Mirror.
            // Rebind before issuing a request; the prior capture is retired.
            start(session: session)
            return
        }
        // Polling must not continually invalidate a request on a slow network.
        // Explicit refreshes while one runs retain a trailing fetch instead.
        guard inboxRequestID == nil else {
            if !inboxOnly { inboxRefreshQueued = true }
            return
        }
        let requestID = UUID(); inboxRequestID = requestID
        if inboxOnly { homeRetryPending = true }
        let precedingProof = inboxProofRevision
        refreshRevision &+= 1
        let revision = refreshRevision
        Task { @MainActor in
            @MainActor func ownsScope() -> Bool {
                !Task.isCancelled && self.badgeSession === session && self.statsSession == statsEpoch &&
                    self.store === store && session.ownsSignedRoomRead(client, generation: statsEpoch, store: store)
            }
            // rows - real summaries, same mapping the web home uses;
            // R64 web parity: the main list EXCLUDES archived chats
            let page = try? await session.refreshCanonicalInbox(client: client, epoch: statsEpoch, store: store)
            guard inboxRequestID == requestID else { return }
            inboxRequestID = nil; homeRetryPending = false
            let trailing = inboxRefreshQueued; inboxRefreshQueued = false
            guard ownsScope(), session.isForeground else { return }
            if revision == refreshRevision, precedingProof == inboxProofRevision {
                if let page { acceptCanonicalInbox(page, viewerId: client.userId) }
                else { homeInboxAvailability = .unavailable }
            }
            if trailing { refresh(); return }
            guard !inboxOnly, ownsScope(), revision == refreshRevision else { return }
            // profile row (tolerant subset), stats, coins
            // Keep the endpoint and credential in the SAME captured API client.
            // Never attach an old client's bearer to the global, mutable gateway.
            if let loaded = try? await MirrorProfileRow.fetch(using: client) {
                guard ownsScope(), revision == refreshRevision else { return }
                profile = loaded
            }
            guard ownsScope(), revision == refreshRevision else { return }
            // Account aggregates are not inbox data; do not fetch them on the five-second inbox cadence.
            if Date() >= statsNextRead,
               badgeSession?.ownsSignedRoomRead(client, generation: statsEpoch, store: store) == true {
                let nextRead = Date().addingTimeInterval(60)
                statsNextRead = nextRead
                let summary = try? await client.userStats(client.userId)
                guard ownsScope(), statsSession == statsEpoch, statsNextRead == nextRead,
                      badgeSession?.ownsSignedRoomRead(client, generation: statsEpoch, store: store) == true else { return }
                stats = summary
            }
            guard ownsScope(), revision == refreshRevision else { return }
            if let w = try? await client.wallet() {
                guard ownsScope(), revision == refreshRevision else { return }
                coins = w.coins
            }
        }
    }
}

enum MirrorRowTime {
    static func short(_ iso: String?) -> String {
        guard let iso, let date = MirrorISO.parse(iso) else { return "" }
        let cal = Calendar.current
        if cal.isDateInToday(date) { return MirrorISO.hhmm.string(from: date) }
        if cal.isDateInYesterday(date) { return "Yesterday" }
        return MirrorISO.day.string(from: date)
    }
}

enum MirrorISO {
    static func parse(_ iso: String?) -> Date? {
        guard let iso else { return nil }
        if let d = ISO8601DateFormatter().date(from: iso) { return d }
        let fmt = DateFormatter()
        fmt.dateFormat = "yyyy-MM-dd'T'HH:mm:ss.SSSZ"
        return fmt.date(from: iso)
    }
    static let hhmm: DateFormatter = {
        let f = DateFormatter(); f.dateFormat = "HH:mm"; return f
    }()
    static let day: DateFormatter = {
        let f = DateFormatter(); f.dateFormat = "MMM d"; return f
    }()
}

private enum MirrorDockSheet: String, Identifiable {
    case settings, calls, saved, stories
    var id: String { rawValue }
}

private struct MirrorNativeRoomRoute: Identifiable {
    let id = UUID()
    let conversation: WireConversationSummary
    let jump: String?
    var openMaskControls = false
}

struct MirrorRootView: View {
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    @StateObject private var model = MirrorViewModel()
    @State private var tab: Int = 0
    @State private var openRow: MirrorViewModel.MirrorRow?
    @State private var nativeRoute: MirrorNativeRoomRoute?
    @State private var homeSheet: MirrorHomeSheet?
    @State private var dockSheet: MirrorDockSheet?
    @State private var searchRequested = false
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @Environment(\.colorScheme) private var scheme
    @Environment(\.exploreProfileShellAllowsNavigation) private var parentAllowsExploreProfile

    @MainActor private func canPresentExploreProfile() -> Bool {
        parentAllowsExploreProfile() && (tab == 1 || tab == 3) && openRow == nil &&
            nativeRoute == nil && homeSheet == nil && dockSheet == nil
    }

    private var activeTab: PulseTab? {
        switch tab {
        case 1: return .contacts
        case 2: return .hub
        case 3: return .profile
        case 4: return .calls
        case 5: return nil
        default: return .chats
        }
    }

    private func activate(_ destination: PulseTab) {
        switch destination {
        case .chats: tab = 0
        case .contacts: tab = 1
        case .hub: tab = 2
        case .profile: tab = 3
        case .calls: tab = 4
        }
    }

    private func enterRoom(_ row: MirrorViewModel.MirrorRow) {
        if row.isDirectChat, (try? session.store?.isDmRetired(row.id)) == true {
            session.toasts.show("This chat was deleted for both participants.")
            return
        }
        // The native group room owns durable masked sends and expiring reveal proofs.
        // Re-enter it on ordinary inbox taps too, not just mask controls or deep links.
        if row.isGroup && row.id.hasPrefix("g_"),
           let owner = session.viewer?.id, session.ready, session.api.userId == owner,
           let store = session.store, let record = try? store.cachedConversation(id: row.id),
           let raw = record.wireJson,
           let summary = try? JSONDecoder().decode(WireConversationSummary.self, from: Data(raw.utf8)),
           summary.id == row.id, summary.isGroup, summary.members.contains(where: { $0.id == owner }) {
            openRow = nil
            nativeRoute = MirrorNativeRoomRoute(conversation: summary, jump: nil)
        } else { openRow = row }
    }

    @ViewBuilder private var panel: some View {
        switch tab {
        case 5:
            UpdatesReaderView(session: session).id(session.sessionGeneration)
        case 4:
            CallsHistoryView(session: session, onOpenConversation: { room in
                activate(.chats)
                session.pendingLinkedRoomId = room
            }, embedded: true)
        case 3:
            MirrorProfileView(model: model, session: session, prefs: prefs,
                onSettings: { dockSheet = .settings }, onSaved: { dockSheet = .saved },
                onExploreProfile: { user in
                    guard tab == 3, canPresentExploreProfile() else { return }
                    activate(.contacts)
                    session.requestOpenUser(user, name: nil)
                })
        case 1:
            ContactsView(session: session, onOpenRoom: { room in
                guard let owner = session.viewer?.id else { return }
                enterRoom(MirrorViewModel.buildRow(summary: room, viewerId: owner))
            })
        case 2:
            AnuxeveNotificationsView(session: session, onOpenRoom: { room in
                guard let owner = session.viewer?.id else { return }
                enterRoom(MirrorViewModel.buildRow(summary: room, viewerId: owner))
            })
        default:
            MirrorHomeView(model: model, session: session, activeSheet: $homeSheet,
                searchRequested: $searchRequested, onOpen: { enterRoom($0) },
                onStories: { dockSheet = .stories },
                onNotifications: { activate(.hub) })
        }
    }

    private var shell: some View {
        VStack(spacing: 0) {
            panel.frame(maxWidth: .infinity, maxHeight: .infinity)
            MirrorDock(active: activeTab, unread: model.totalUnread, onTab: activate, onUpdates: { tab = 5 })
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .environment(\.exploreProfileShellAllowsNavigation, canPresentExploreProfile)
    }

    var body: some View {
        ZStack {
            if prefs.uiTheme.seasonalAppearance != nil {
                PulseSeasonalBackdrop().ignoresSafeArea()
            } else {
                LinearGradient(colors: [MirrorArt.sceneTop, MirrorArt.sceneMid, MirrorArt.bg], startPoint: .top, endPoint: .bottom)
                    .ignoresSafeArea()
            }
            if let route = nativeRoute {
                // Existing anchored room renderer owns exact jump and reader lifecycle.
                NavigationStack {
                    ChatRoomView(conversation: route.conversation, session: session, prefs: prefs,
                        jumpMessageId: route.jump, readVisitID: route.id, openMaskControls:route.openMaskControls,
                        onLeft: { nativeRoute = nil })
                        .toolbar {
                            ToolbarItem(placement: .topBarLeading) {
                                Button("Back to chats", systemImage: "chevron.left") { nativeRoute = nil }
                            }
                        }
                }
                .id(route.id)
            } else if let row = openRow {
                MirrorRoomView(row: row, session: session, onBack: {
                    if openRow?.id == row.id { openRow = nil }
                }, onMaskControls: { room in
                    guard session.ready,session.isForeground,openRow?.id==room.id,room.isGroup,room.id.hasPrefix("g_") else{return}
                    openRow=nil
                    nativeRoute=MirrorNativeRoomRoute(conversation:room,jump:nil,openMaskControls:true)
                })
                    .id("\(row.id):\(session.sessionGeneration)")
            } else {
                shell
            }
        }
        .sheet(item: $homeSheet) { sheet in
            MirrorHomeSheetView(sheet: sheet, model: model, session: session, onOpenRow: { row in
                homeSheet = nil
                enterRoom(row)
            })
        }
        .sheet(item: $dockSheet) { sheet in
            switch sheet {
            case .settings:
                SettingsView(session: session, prefs: prefs, onOpenHub: { dockSheet = nil; activate(.hub) })
            case .calls:
                CallsHistoryView(session: session, onOpenConversation: { room in
                    dockSheet = nil
                    session.pendingLinkedRoomId = room
                })
            case .saved:
                SavedLibraryView(session: session) { conversation, message in
                    dockSheet = nil
                    session.requestOpenRoom(conversation, jumpMessageId: message)
                }
            case .stories:
                StoriesView(session: session)
            }
        }
        .onReceive(session.$pendingOpenRoom) { request in
            guard let request, session.ready, session.viewer?.id != nil else { return }
            let jump = session.pendingJumpMessageId
            _ = session.consumePendingOpenRoom()
            session.consumePendingJumpMessageId()
            dockSheet = nil
            homeSheet = nil
            openRow = nil
            tab = 0
            nativeRoute = MirrorNativeRoomRoute(conversation: request, jump: jump)
        }
        .onAppear { model.start(session: session) }
        .onDisappear { model.stop() }
    }
}

// MARK: - Home

struct MirrorHomeView: View {
    @ObservedObject var model: MirrorViewModel
    @ObservedObject var session: PulseSession
    // R106 - owned by MirrorRootView so the FAB presents the same sheets.
    @Binding var activeSheet: MirrorHomeSheet?
    @Binding var searchRequested: Bool
    let onOpen: (MirrorViewModel.MirrorRow) -> Void
    let onStories: () -> Void
    let onNotifications: () -> Void

    // R64 - live filters (web rails), search, kebab menu, row long-press
    @State private var chip: Int = 0
    @State private var searching = false
    @State private var query = ""
    @State private var kebabOpen = false
    @State private var optionsRow: MirrorViewModel.MirrorRow?

    private var emptyInboxPanel: some View {
        let hasQuery = !query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        let title = hasQuery ? "No matching chats" : chip == 1 ? "No unread chats" : chip == 2 ? "No group chats" : "No chats here yet"
        let detail = hasQuery ? "Try a different word or check the spelling."
            : chip == 1 ? "You’re caught up."
            : chip == 2 ? "Your group conversations will appear here."
            : "Start a conversation to see it here."
        return VStack(spacing: 6) {
            Text(title).font(.subheadline.weight(.semibold)).foregroundStyle(MirrorArt.text)
            Text(detail).font(.footnote).foregroundStyle(MirrorArt.textSoft)
            if hasQuery || chip != 0 {
                Button {
                    if hasQuery { query = "" } else { chip = 0 }
                } label: {
                    Text(hasQuery ? "Clear search" : "Show all chats")
                        .font(.footnote.weight(.semibold))
                        .frame(minHeight: 44)
                        .contentShape(Rectangle())
                }
            }
        }
        .multilineTextAlignment(.center)
        .frame(maxWidth: .infinity)
        .modifier(PulseBotanicalPanelChrome())
    }

    private var visibleRows: [MirrorViewModel.MirrorRow] {
        let base: [MirrorViewModel.MirrorRow]
        switch chip {
        case 1: base = model.rows.filter { $0.unread > 0 || $0.manualUnread }
        case 2: base = model.rows.filter { $0.isGroup }
        default: base = model.rows
        }
        if query.trimmingCharacters(in: .whitespaces).isEmpty { return base }
        let q = query.lowercased()
        return base.filter { $0.title.lowercased().contains(q) || $0.preview.lowercased().contains(q) }
    }

    var body: some View {
        ZStack(alignment: .topTrailing) {
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    HStack {
                        Text("Chats")
                            .font(.system(size: 26, weight: .bold))
                            .foregroundColor(MirrorArt.text)
                        Spacer()
                        Button {
                            withAnimation { searching = true }
                        } label: {
                            Image(systemName: "magnifyingglass").font(.system(size: 20)).foregroundColor(MirrorArt.text)
                                .frame(width: 44, height: 44)
                        }
                        Button {
                            PulseHaptics.tap()
                            onNotifications()
                        } label: {
                            Image(systemName: "bell").font(.system(size: 20)).foregroundColor(MirrorArt.text)
                                .frame(width: 44, height: 44)
                                .overlay(alignment: .topTrailing) {
                                    if session.incomingSparkCount > 0 {
                                        Circle().fill(MirrorArt.badgeTop).frame(width: 7, height: 7).padding(6)
                                    }
                                }
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("Notifications")
                        .accessibilityValue(session.incomingSparkCount > 0 ? "\(session.incomingSparkCount) pending requests" : "")
                        Button {
                            kebabOpen = true
                        } label: {
                            Image(systemName: "ellipsis").font(.system(size: 20)).foregroundColor(MirrorArt.text)
                                .frame(width: 44, height: 44)
                        }
                    }
                    .padding(.horizontal, 12).padding(.top, 10).padding(.bottom, 6)

                    if searching {
                        HStack(spacing: 10) {
                            HStack(spacing: 10) {
                                Image(systemName: "magnifyingglass").font(.system(size: 14)).foregroundColor(MirrorArt.faint)
                                TextField("Search chats and messages…", text: $query)
                                    .font(.system(size: 14)).foregroundColor(MirrorArt.text)
                                    .autocorrectionDisabled()
                                if !query.isEmpty {
                                    Button {
                                        query = ""
                                    } label: {
                                        Image(systemName: "xmark.circle.fill").font(.system(size: 14)).foregroundColor(MirrorArt.dim)
                                    }
                                }
                            }
                            .padding(.horizontal, 16).frame(height: 40)
                            .background(MirrorArt.glass7)
                            .overlay(Capsule().strokeBorder(MirrorArt.hairline, lineWidth: 1))
                            .clipShape(Capsule())
                            Button {
                                searching = false
                                query = ""
                            } label: {
                                Image(systemName: "xmark").font(.system(size: 18)).foregroundColor(MirrorArt.dim)
                                    .frame(width: 40, height: 40)
                            }
                        }
                        .padding(.horizontal, 12).padding(.bottom, 8)
                    }

                    Button(action: onStories) {
                        Label("Stories", systemImage: "sparkles")
                            .font(.subheadline.weight(.semibold))
                            .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                    }
                    .buttonStyle(.plain)
                    .padding(.horizontal, 14)

                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack(spacing: 6) {
                            MirrorChipText(label: "All", active: chip == 0) { chip = 0 }
                            MirrorChipCount(label: "Unread", count: model.totalUnread, active: chip == 1) { chip = 1 }
                            MirrorChipText(label: "Groups", active: chip == 2) { chip = 2 }
                        }
                        .padding(.horizontal, 12)
                    }
                    .padding(.vertical, 6)

                    ForEach(visibleRows) { row in
                        MirrorRowView(row: row)
                            .contentShape(Rectangle())
                            .onTapGesture { onOpen(row) }
                            .onLongPressGesture(minimumDuration: 0.45) { optionsRow = row }
                    }
                    if visibleRows.isEmpty {
                        Group {
                            switch model.homeInboxAvailability {
                            case .awaiting:
                                PulseConversationLoadingRows(count: 4, title: "Checking conversations", darkSurface: true)
                            case .unavailable:
                                if model.homeRetryPending {
                                    Text("Checking conversations…").font(.subheadline).foregroundStyle(MirrorArt.text)
                                        .frame(maxWidth: .infinity, minHeight: 48)
                                } else {
                                    PulseRecoveryNotice(message: model.rows.isEmpty
                                                        ? "Couldn’t confirm whether there are any conversations."
                                                        : "Couldn’t refresh. Only saved conversations are shown.",
                                                        actionLabel: "Retry conversations", pinnedDark: true,
                                                        onAction: { model.retryHomeInbox() })
                                }
                            case .confirmed:
                                emptyInboxPanel
                            }
                        }
                        .padding(.horizontal, 16).padding(.vertical, 18)
                    }
                }
                .frame(maxWidth: 560)
                .frame(maxWidth: .infinity)
            }

            if kebabOpen {
                MirrorHomeKebab(
                    archivedCount: model.archivedRows.count,
                    onDismiss: { kebabOpen = false },
                    onSearch: { kebabOpen = false; withAnimation { searching = true } },
                    onNewChat: { kebabOpen = false; activeSheet = .newChat },
                    onNewGroup: { kebabOpen = false; activeSheet = .newGroup },
                    onContacts: { kebabOpen = false; activeSheet = .contacts },
                    onArchived: { kebabOpen = false; activeSheet = .archived }
                )
            }
        }
        .sheet(item: $optionsRow) { row in
            MirrorRowOptions(row: row, session: session, onDone: { model.refresh() })
        }
        .onChange(of: searchRequested, initial: true) { _, requested in
            if requested { searching = true; searchRequested = false }
        }
        // R106 - the MirrorHomeSheet sheets moved to MirrorRootView (the
        // hoisted binding serves both the kebab and the FAB).
    }
}

/// R64 - the home kebab rows the mirror makes REAL natively (no dead taps).
struct MirrorHomeKebab: View {
    let archivedCount: Int
    let onDismiss: () -> Void
    let onSearch: () -> Void
    let onNewChat: () -> Void
    let onNewGroup: () -> Void
    let onContacts: () -> Void
    let onArchived: () -> Void

    var body: some View {
        ZStack {
            Color.black.opacity(0.001)
                .contentShape(Rectangle())
                .onTapGesture { onDismiss() }
            VStack(alignment: .leading, spacing: 0) {
                MirrorKebabRow(icon: "magnifyingglass", label: "Search", action: onSearch)
                MirrorKebabRow(icon: "bubble.left", label: "New chat", action: onNewChat)
                MirrorKebabRow(icon: "person.2", label: "New group", action: onNewGroup)
                MirrorKebabRow(icon: "book", label: "Contacts", action: onContacts)
                MirrorKebabRow(icon: "archivebox", label: "Archived", trailing: "\(archivedCount)", action: onArchived)
            }
            .frame(width: 240)
            .modifier(MirrorSeasonalMenuChrome())
            .padding(.trailing, 12)
            .padding(.top, 60)
            .shadow(color: .black.opacity(0.5), radius: 18, y: 8)
        }
    }
}

private struct MirrorSeasonalMenuChrome: ViewModifier {
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    func body(content: Content) -> some View {
        let seasonal = botanicalTheme.seasonalAppearance != nil
        let shape = RoundedRectangle(cornerRadius: 16)
        content
            .background(shape.fill(seasonal ? PulseTheme.emberChrome : MirrorArt.gapInk.opacity(0.95)))
            .overlay(shape.strokeBorder(seasonal ? PulseTheme.emberGlowTop.opacity(0.22) : MirrorArt.hairline, lineWidth: 1))
            .clipShape(shape)
    }
}

struct MirrorKebabRow: View {
    let icon: String
    let label: String
    var trailing: String = ""
    let action: () -> Void
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    private var iconInk: Color {
        botanicalTheme.seasonalAppearance == nil ? MirrorArt.dim : PulseTheme.emberGlowTop
    }

    var body: some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Image(systemName: icon).font(.system(size: 15)).foregroundColor(iconInk).frame(width: 20)
                    .accessibilityHidden(true)
                Text(label).font(.system(size: 13.5, weight: .medium)).foregroundColor(MirrorArt.text)
                Spacer(minLength: 0)
                if !trailing.isEmpty {
                    Text(trailing).font(.system(size: 11, weight: .semibold)).foregroundColor(MirrorArt.textSoft)
                }
            }
            .padding(.horizontal, 12).padding(.vertical, 11)
            .frame(minHeight: 44)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

/// Sheet destinations behind the home kebab (all gateway-backed).
enum MirrorHomeSheet: String, Identifiable {
    case newChat, newGroup, contacts, archived
    var id: String { rawValue }
}

struct MirrorHomeSheetView: View {
    let sheet: MirrorHomeSheet
    @ObservedObject var model: MirrorViewModel
    @ObservedObject var session: PulseSession
    let onOpenRow: (MirrorViewModel.MirrorRow) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var users: [WireUser] = []
    @State private var directoryError: String?
    @State private var directoryRevision = 0
    @State private var query = ""
    @State private var groupName = ""
    @State private var picked: Set<String> = []
    @State private var busy = false
    @State private var creationError: String?
    @State private var creationTask: Task<Void, Never>?

    private var filteredUsers: [WireUser] {
        let q = query.trimmingCharacters(in: .whitespaces).lowercased()
        if q.isEmpty { return users }
        return users.filter { $0.name.lowercased().contains(q) }
    }

    var body: some View {
        MirrorPanel(title: panelTitle) {
            if sheet == .newGroup {
                TextField("Group name", text: $groupName)
                    .font(.system(size: 14)).foregroundColor(MirrorArt.text)
                    .padding(.horizontal, 16).frame(height: 40)
                    .background(MirrorArt.glass7)
                    .overlay(Capsule().strokeBorder(MirrorArt.hairline, lineWidth: 1))
                    .clipShape(Capsule())
                    .padding(.bottom, 8)
            }
            if let creationError { MirrorPanelHint(creationError) }
            if busy && sheet != .newGroup { MirrorPanelHint("Opening chat…") }
            if sheet == .archived {
                MirrorPanelScroll {
                    if model.archivedRows.isEmpty {
                        VStack(spacing: 10) {
                            Image(systemName: "archivebox")
                                .font(.system(size: 22, weight: .medium))
                                .foregroundStyle(MirrorArt.accent)
                                .accessibilityHidden(true)
                            MirrorPanelHint("Nothing archived")
                        }
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 18)
                    }
                    ForEach(model.archivedRows) { row in
                        MirrorPanelUserRow(
                            name: row.title,
                            color: row.color,
                            isGroup: row.isGroup,
                            id: row.id,
                            subtitle: row.preview,
                            trailingIcon: "arrow.up.bin",
                            onTap: { onOpenRow(row) }
                        )
                    }
                }
            } else {
                MirrorPanelSearch(query: $query)
                if let directoryError {
                    Button(directoryError + " Tap to retry.") { directoryRevision += 1 }
                        .font(.caption).foregroundStyle(MirrorArt.accent).padding(8)
                }
                MirrorPanelScroll {
                    ForEach(filteredUsers) { user in
                        if sheet == .newGroup {
                            MirrorPanelUserRow(
                                name: user.name,
                                color: user.color,
                                isGroup: false,
                                id: user.id,
                                subtitle: "",
                                checked: picked.contains(user.id),
                                onTap: {
                                    if picked.contains(user.id) { picked.remove(user.id) } else { picked.insert(user.id) }
                                }
                            )
                        } else {
                            MirrorPanelUserRow(
                                name: user.name,
                                color: user.color,
                                isGroup: false,
                                id: user.id,
                                subtitle: user.about ?? "",
                                onTap: { openOrCreateDM(with: user) }
                            )
                        }
                    }
                }
                if sheet == .newGroup {
                    Button {
                        createGroup()
                    } label: {
                        Text(busy ? "Creating…" : "Create group")
                            .font(.system(size: 14, weight: .semibold))
                            .foregroundColor(canCreateGroup ? .white : MirrorArt.faint)
                            .frame(maxWidth: .infinity)
                            .frame(height: 44)
                            .background(canCreateGroup ? MirrorArt.accent : MirrorArt.glass7)
                            .clipShape(Capsule())
                    }
                    .buttonStyle(.plain)
                    .disabled(!canCreateGroup)
                }
            }
        }
        .disabled(busy)
        .onDisappear { creationTask?.cancel() }
        .onChange(of: session.sessionGeneration) { _, _ in creationTask?.cancel(); dismiss() }
        .task(id: directoryRevision) {
            let epoch = session.sessionGeneration, api = session.api, store = session.store
            guard session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
            do {
                let loaded = try await api.users()
                guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
                users = loaded.filter { $0.id != api.userId }
                directoryError = nil
            } catch is CancellationError {} catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store) else { return }
                directoryError = "People could not be loaded."
            }
        }
    }

    private var panelTitle: String {
        switch sheet {
        case .newChat: return "New chat"
        case .newGroup: return "New group"
        case .contacts: return "Contacts"
        case .archived: return "Archived"
        }
    }

    private var canCreateGroup: Bool {
        !groupName.trimmingCharacters(in: .whitespaces).isEmpty && picked.count >= 2 && !busy
    }

    private func openOrCreateDM(with user: WireUser) {
        guard !busy, let viewer = session.viewer else { return }
        if let existing = model.cachedDirectConversation(viewerId: viewer.id, peerId: user.id) {
            onOpenRow(MirrorViewModel.buildRow(summary: existing, viewerId: viewer.id))
            return
        }
        createConversation(memberIds: [user.id], isGroup: false, name: nil)
    }

    private func createGroup() {
        guard canCreateGroup else { return }
        createConversation(memberIds: Array(picked), isGroup: true,
            name: groupName.trimmingCharacters(in: .whitespaces))
    }

    private func createConversation(memberIds: [String], isGroup: Bool, name: String?) {
        guard !busy, let viewer = session.viewer else { return }
        let client = session.api, epoch = session.sessionGeneration
        busy = true
        creationError = nil
        creationTask = Task { @MainActor in
            defer {
                busy = false
                if session.sessionGeneration == epoch { session.noteInboxChanged(); model.refresh() }
            }
            do {
                let created = try await PulseConversationNavigation.create(viewerId: viewer.id, memberIds: memberIds, isGroup: isGroup) {
                    try await client.createConversation(memberIds: memberIds, isGroup: isGroup, name: name)
                }
                guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                if isGroup {
                    guard let store = session.store else { throw PulseAPIClient.Failure(kind: .server, message: "Local chat storage isn't ready.") }
                    try store.upsert(conversations: [created.toDomain()])
                    try await client.acknowledgeGroupCreation(memberIds: memberIds, name: name, receipt: created)
                    guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                }
                model.acceptCreatedConversation(created, viewerId: viewer.id)
                // Open the returned identity directly; refresh() is asynchronous.
                onOpenRow(MirrorViewModel.buildRow(summary: created, viewerId: viewer.id))
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                creationError = isGroup ? "Couldn't confirm group creation. Check Chats before retrying."
                    : "Couldn't open this chat. Reconnect and try again."
            }
        }
    }
}

/// Row long-press options - the web ChatOptionsSheet rows, real API calls.
struct MirrorRowOptions: View {
    let row: MirrorViewModel.MirrorRow
    @ObservedObject var session: PulseSession
    let onDone: () -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var muteStrip = false
    @State private var note = ""
    @State private var busy = false
    @State private var actionTask: Task<Void, Never>?

    var body: some View {
        MirrorPanel(title: row.title) {
            if muteStrip {
                MirrorPanelHint("Mute for")
                HStack(spacing: 6) {
                    ForEach(["8h", "1w", "Always"], id: \.self) { preset in
                        Button {
                            mute(until: preset == "8h" ? "8h" : preset == "1w" ? "1w" : "always")
                        } label: {
                            Text(preset)
                                .font(.system(size: 12, weight: .semibold)).foregroundColor(MirrorArt.textSoft)
                                .frame(maxWidth: .infinity).frame(height: 36)
                                .background(MirrorArt.glass7)
                                .clipShape(RoundedRectangle(cornerRadius: 10))
                        }
                        .buttonStyle(.plain)
                    }
                }
            } else {
                MirrorPanelOption(icon: row.pinned ? "pin.slash" : "pin", label: row.pinned ? "Unpin from top" : "Pin to top") {
                    perform { _ = try await $0.setPinned(conversationId: row.id, pinned: !row.pinned) }
                }
                MirrorPanelOption(icon: "archivebox", label: "Archive chat") {
                    perform { _ = try await $0.archive(conversationId: row.id, archived: true) }
                }
                MirrorPanelOption(icon: row.manualUnread ? "envelope.open" : "envelope", label: row.manualUnread ? "Clear unread reminder" : "Mark as unread") {
                    perform { try await $0.markUnread(conversationId: row.id, on: !row.manualUnread) }
                }
                MirrorPanelOption(icon: "checkmark.circle", label: "Mark as read") {
                    perform(readAll: true) {
                        try await $0.markRead(conversationId: row.id, privateRead: !session.mayShareOutgoingReadReceipt)
                    }
                }
                MirrorPanelOption(icon: "bell.slash", label: "Mute notifications") { muteStrip = true }
            }
            if busy { MirrorPanelHint("Updating…") }
            if !note.isEmpty { MirrorPanelHint(note) }
        }
        .disabled(busy)
        .onDisappear { actionTask?.cancel() }
        .onChange(of: session.sessionGeneration) { _, _ in actionTask?.cancel(); dismiss() }
    }

    private func finish() { onDone(); dismiss() }

    private func perform(readAll: Bool = false, _ work: @escaping (PulseAPIClient) async throws -> Void) {
        guard !busy else { return }
        let client = session.api, epoch = session.sessionGeneration, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        busy = true
        note = ""
        actionTask = Task { @MainActor in
            defer {
                busy = false
                if session.ownsSignedRoomRead(client, generation: epoch, store: store) {
                    // Includes an uncertain/lost response: fetch truth, never
                    // mark local rows read or depend on a socket echo.
                    session.reconcileReadAction(row.id, all: readAll, epoch: epoch)
                }
            }
            do {
                guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                try await work(client)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                finish()
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
                note = "Couldn't confirm this change. Reconnect and try again."
            }
        }
    }

    private func mute(until: String?) {
        perform { _ = try await $0.setMuted(conversationId: row.id, until: until) }
    }
}

/// Shared dark artboard panel chrome for every mirror sheet.
struct MirrorPanel<Content: View>: View {
    let title: String
    @ViewBuilder var content: Content
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack {
                Text(title).font(.system(size: 18, weight: .bold)).foregroundColor(MirrorArt.text)
                Spacer()
                Button {
                    dismiss()
                } label: {
                    Image(systemName: "xmark").font(.system(size: 14)).foregroundColor(MirrorArt.controlAccent)
                        .frame(width: 44, height: 44)
                        .background(MirrorArt.controlField)
                        .clipShape(Circle())
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Close sheet")
            }
            .padding(.bottom, 12)
            content
        }
        .padding(16)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(botanicalTheme.seasonalAppearance == nil
            ? Color(red: 0x1C/255.0, green: 0x16/255.0, blue: 0x10/255.0)
            : PulseTheme.emberChrome)
        .overlay(RoundedRectangle(cornerRadius: 24).strokeBorder(MirrorArt.controlRim, lineWidth: 1))
        .clipShape(RoundedRectangle(cornerRadius: 24))
    }
}

struct MirrorPanelScroll<Content: View>: View {
    @ViewBuilder var content: Content
    var body: some View {
        ScrollView { VStack(alignment: .leading, spacing: 0) { content } }
            .frame(maxHeight: 380)
    }
}

struct MirrorPanelSearch: View {
    @Binding var query: String
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: "magnifyingglass").font(.system(size: 14)).foregroundColor(MirrorArt.controlAccent)
                .accessibilityHidden(true)
            TextField("Search people…", text: $query)
                .font(.system(size: 14)).foregroundColor(MirrorArt.text)
                .tint(botanicalTheme.seasonalAppearance == nil ? Color.accentColor : MirrorArt.controlAccent)
            if !query.isEmpty {
                Button { query = "" } label: {
                    Image(systemName: "xmark.circle.fill")
                        .foregroundStyle(MirrorArt.controlAccent)
                        .frame(minWidth: 44, minHeight: 44)
                }
                .buttonStyle(PulseButtonStyle())
                .accessibilityLabel("Clear search")
            }
        }
        .padding(.horizontal, 16).frame(minHeight: 48)
        .background(MirrorArt.controlField)
        .overlay(Capsule().strokeBorder(MirrorArt.controlRim, lineWidth: 1))
        .clipShape(Capsule())
        .padding(.bottom, 8)
    }
}

struct MirrorPanelHint: View {
    let text: String
    init(_ text: String) { self.text = text }
    var body: some View {
        Text(text)
            .font(.system(size: 10, weight: .bold))
            .kerning(1.2)
            .foregroundColor(MirrorArt.faint)
            .padding(.horizontal, 8).padding(.vertical, 6)
    }
}

struct MirrorPanelUserRow: View {
    let name: String
    let color: String?
    let isGroup: Bool
    let id: String
    var subtitle: String = ""
    var trailingIcon: String? = nil
    var checked: Bool? = nil
    let onTap: () -> Void

    var body: some View {
        Button(action: onTap) {
            HStack(spacing: 10) {
                MirrorAvatarTile(name: name, color: color, isGroup: isGroup, id: id, online: false, showPresence: false, size: isGroup ? 44 : 38, corner: isGroup ? 14 : 19)
                VStack(alignment: .leading, spacing: 1) {
                    Text(name).font(.system(size: 14, weight: .semibold)).foregroundColor(MirrorArt.text).lineLimit(1)
                    if !subtitle.isEmpty {
                        Text(subtitle).font(.system(size: 11)).foregroundColor(MirrorArt.faint).lineLimit(1)
                    }
                }
                Spacer(minLength: 0)
                if let checked {
                    ZStack {
                        Circle().fill(checked ? MirrorArt.controlAccent : MirrorArt.controlField)
                            .overlay(Circle().strokeBorder(checked ? Color.clear : MirrorArt.controlRim, lineWidth: 1))
                        if checked {
                            Image(systemName: "check").font(.system(size: 11, weight: .bold)).foregroundColor(MirrorArt.pillInk)
                        }
                    }
                    .frame(width: 22, height: 22)
                    .accessibilityHidden(true)
                }
                if let trailingIcon {
                    Image(systemName: trailingIcon).font(.system(size: 14)).foregroundColor(MirrorArt.dim)
                }
            }
            .padding(.horizontal, 4).padding(.vertical, 6)
            .contentShape(Rectangle())
        }
        .buttonStyle(PulseButtonStyle())
        .accessibilityAddTraits(checked == true ? .isSelected : [])
    }
}

struct MirrorPanelOption: View {
    let icon: String
    let label: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: 12) {
                Image(systemName: icon).font(.system(size: 15)).foregroundColor(MirrorArt.dim).frame(width: 20)
                Text(label).font(.system(size: 13.5, weight: .medium)).foregroundColor(MirrorArt.text)
                Spacer(minLength: 0)
            }
            .padding(.horizontal, 12).padding(.vertical, 11)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

struct MirrorChipText: View {
    let label: String
    let active: Bool
    var action: (() -> Void)? = nil
    var body: some View {
        Button {
            action?()
        } label: {
            Text(label)
                .font(.footnote.weight(.semibold))
                .foregroundColor(active ? MirrorArt.text : MirrorArt.textSoft)
                .padding(.horizontal, 14).padding(.vertical, 6)
                .frame(minHeight: 44)
                .contentShape(Capsule())
                .background(active ? MirrorArt.chipActive : MirrorArt.chip)
                .clipShape(Capsule())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(label) filter")
        .accessibilityAddTraits(active ? .isSelected : [])
    }
}

struct MirrorChipCount: View {
    let label: String
    let count: Int
    var active: Bool = false
    var action: (() -> Void)? = nil
    var body: some View {
        Button {
            action?()
        } label: {
            HStack(spacing: 6) {
                if count > 0 {
                    Text(count > 99 ? "99+" : "\(count)")
                        .font(.caption2.weight(.bold)).foregroundColor(.white)
                        .padding(.horizontal, 5)
                        .frame(minWidth: 18, minHeight: 18)
                        .background(MirrorArt.red).clipShape(Capsule())
                        .accessibilityHidden(true)
                }
                Text(label).font(.footnote.weight(.semibold)).foregroundColor(active ? MirrorArt.text : MirrorArt.textSoft)
            }
            .padding(.horizontal, 14).padding(.vertical, 6)
            .frame(minHeight: 44)
            .contentShape(Capsule())
            .background(active ? MirrorArt.chipActive : MirrorArt.chip)
            .clipShape(Capsule())
        }
        .buttonStyle(.plain)
        .accessibilityLabel("\(label) filter")
        .accessibilityValue(count > 0 ? "\(count) unread chats" : "")
        .accessibilityAddTraits(active ? .isSelected : [])
    }
}

/**
 * R64 - web ArtConversationRow anatomy verbatim: L1 name (baseline) with the
 * streak chip + time on the RIGHT (web items-baseline); L2 typing/Draft/
 * preview with the rotated FILLED pin, the BellOff muted chip and the FLAT
 * signal-red 18pt art-badge (the old gradient pill is dead on the web).
 */
struct MirrorRowView: View {
    let row: MirrorViewModel.MirrorRow
    var body: some View {
        HStack(alignment: .center, spacing: 12) {
            MirrorAvatarTile(name: row.title, color: row.color, isGroup: row.isGroup, id: row.id, online: row.online,
                showPresence: !row.isGroup, size: 50, corner: row.isGroup ? 14 : 25, groupPhoto: row.groupPhoto,
                avatarPath: row.avatarPath, avatarSubject: row.avatarSubject)
            VStack(alignment: .leading, spacing: 2) {
                // L1 - name ... streak chip + time (baseline feel)
                HStack(alignment: .firstTextBaseline, spacing: 6) {
                    Text(row.title).font(.system(size: 15, weight: .semibold)).foregroundColor(MirrorArt.text).lineLimit(1)
                    PulseVerifiedMark(badge: row.verificationBadge)
                    Spacer(minLength: 8)
                    if row.streak > 0 {
                        HStack(spacing: 2) {
                            Image(systemName: "flame").font(.system(size: 9)).foregroundColor(MirrorArt.dim)
                            Text("\(row.streak)").font(.system(size: 10, weight: .bold)).foregroundColor(MirrorArt.dim)
                        }
                        .padding(.horizontal, 6).padding(.vertical, 2)
                        .background(MirrorArt.chip)
                        .overlay(Capsule().strokeBorder(MirrorArt.hairline, lineWidth: 1))
                        .clipShape(Capsule())
                    }
                    Text(row.time)
                        .font(.system(size: 11, weight: (row.unread > 0 || row.manualUnread) ? .semibold : .regular))
                        .foregroundColor((row.unread > 0 || row.manualUnread) ? MirrorArt.textSoft : MirrorArt.faint)
                }
                // L2 - typing | Draft | preview ... pin + muted + flat red badge
                HStack(spacing: 6) {
                    if let draft = row.draft, !draft.trimmingCharacters(in: .whitespaces).isEmpty {
                        Image(systemName: "pencil.line").font(.system(size: 9)).foregroundColor(MirrorArt.accent)
                        Text("Draft:").font(.system(size: 13, weight: .semibold)).foregroundColor(MirrorArt.accent2)
                        Text(draft).font(.system(size: 13).italic()).foregroundColor(MirrorArt.dim).lineLimit(1)
                    } else {
                        Text(row.preview).font(.system(size: 13)).foregroundColor(MirrorArt.dim).lineLimit(1)
                    }
                    Spacer(minLength: 4)
                    if row.pinned {
                        Image(systemName: "pin.fill")
                            .font(.system(size: 9))
                            .rotationEffect(.degrees(45))
                            .foregroundColor(MirrorArt.faint)
                    }
                    if row.unread > 0 {
                        Text("\(min(row.unread, 99))")
                            .font(.system(size: 11, weight: .bold)).foregroundColor(.white)
                            .padding(.horizontal, 6).frame(height: 18)
                            .background(MirrorArt.red)
                            .clipShape(Capsule())
                    } else if row.manualUnread {
                        Circle().fill(MirrorArt.red).frame(width: 10, height: 10)
                    }
                }
            }
        }
        .padding(.horizontal, 12).padding(.vertical, 10)
    }
}

private extension Optional where Wrapped == String {
    var isNilOrEmpty: Bool {
        switch self {
        case .some(let v): return v.trimmingCharacters(in: .whitespaces).isEmpty
        case .none: return true
        }
    }
}

// Original unit-grid silhouettes; none use an account photo or initials.
struct MirrorMaskGlyph: View {
    let avatar: String
    var size: CGFloat = 24
    @Environment(\.pulseRaisedContrast) private var raised
    @Environment(\.colorSchemeContrast) private var contrast

    private struct Glyph {
        let outline: [(CGFloat, CGFloat)]
        let details: [[(CGFloat, CGFloat)]]
    }

    private static let glyphs: [String: Glyph] = [
        "hare": Glyph(outline: [(4,15), (7,11), (5,4), (7,2), (10,10), (12,10), (14,2), (16,4), (15,11), (19,15), (17,19), (12,22), (7,19)], details: [[(8,15), (10,16)], [(14,16), (16,15)], [(11,18), (12,19), (13,18)]]),
        "heron": Glyph(outline: [(4,21), (9,16), (11,15), (8,11), (8,8), (11,5), (16,6), (22,10), (15,10), (13,11), (17,15), (17,18), (13,21)], details: [[(10,18), (14,16)], [(12,8), (13,8)]]),
        "moth": Glyph(outline: [(12,9), (8,5), (3,4), (3,8), (5,13), (4,17), (7,20), (10,19), (12,16), (14,19), (17,20), (20,17), (19,13), (21,8), (21,4), (16,5)], details: [[(12,11), (9,6)], [(12,11), (15,6)], [(7,10), (10,13)], [(17,10), (14,13)], [(12,12), (12,15)]]),
        "fox": Glyph(outline: [(3,4), (9,8), (15,8), (21,4), (20,14), (17,17), (12,21), (7,17), (4,14)], details: [[(6,8), (9,11)], [(18,8), (15,11)], [(7,13), (10,14)], [(14,14), (17,13)], [(11,17), (12,18), (13,17)]]),
    ]

    var body: some View {
        Group {
            if let cell = PressroomCells.masque(avatar) {
                PressroomMaterial(cell: cell, enabled: !raised && contrast != .increased) { vector }
            } else { vector }
        }.frame(width: size, height: size).accessibilityHidden(true)
    }

    private var vector: some View {
        Canvas { context, bounds in
            guard let glyph = Self.glyphs[avatar] else { return }
            let unit = min(bounds.width, bounds.height) / 28
            func path(_ points: [(CGFloat, CGFloat)], closed: Bool) -> Path {
                var path = Path()
                for (index, point) in points.enumerated() {
                    let p = CGPoint(x: bounds.width / 2 + (point.0 - 12) * unit,
                                    y: bounds.height / 2 + (point.1 - 12) * unit)
                    if index == 0 { path.move(to: p) } else { path.addLine(to: p) }
                }
                if closed { path.closeSubpath() }
                return path
            }
            context.fill(Path(ellipseIn: CGRect(origin: .zero, size: bounds)), with: .color(MirrorArt.faint.opacity(0.18)))
            context.fill(path(glyph.outline, closed: true), with: .color(MirrorArt.text))
            for line in glyph.details {
                context.stroke(path(line, closed: false), with: .color(MirrorArt.bg),
                               style: StrokeStyle(lineWidth: unit, lineCap: .round))
            }
        }
        .frame(width: size, height: size)
        .accessibilityHidden(true)
    }
}

struct MirrorAvatarTile: View {
    let name: String
    let color: String?
    let isGroup: Bool
    let id: String
    let online: Bool
    let showPresence: Bool
    let size: CGFloat
    let corner: CGFloat
    var groupPhoto: String? = nil
    var avatarPath: String? = nil
    var avatarSubject: String? = nil
    @Environment(\.signedGroupPhotoSession) private var groupPhotoSession
    @Environment(\.signedProfileAvatarSession) private var avatarSession

    var body: some View {
        ZStack(alignment: .bottomTrailing) {
            RoundedRectangle(cornerRadius: corner, style: .continuous)
                .fill(LinearGradient(colors: MirrorArt.avatarGradient(color), startPoint: .top, endPoint: .bottom))
                .frame(width: size, height: size)
                .overlay(
                    Text(MirrorArt.initials(name))
                        .font(.system(size: size * 0.34, weight: .semibold)).foregroundColor(.white)
                )
            if isGroup, id.hasPrefix("g_"), let groupPhoto, let groupPhotoSession {
                ProtectedProfileCover(session: groupPhotoSession, subject: id, path: groupPhoto,
                    group: true, transparentPlaceholder: true)
                    .frame(width: size, height: size)
                    .clipShape(RoundedRectangle(cornerRadius: corner, style: .continuous))
                    .accessibilityHidden(true)
            } else if !isGroup, let avatarSession,
                      let file = SignedProfileAvatar.managedFile(avatarPath, for: avatarSession.api.baseURL) {
                SignedProfileAvatar(session: avatarSession, subject: avatarSubject, asset: file)
                    .frame(width: size, height: size)
                    .clipShape(RoundedRectangle(cornerRadius: corner, style: .continuous))
                    .accessibilityHidden(true)
            }
            if showPresence {
                Circle()
                    .fill(online ? MirrorArt.presenceOnline : MirrorArt.presenceOffline)
                    .frame(width: size * 0.28, height: size * 0.28)
                    .overlay(Circle().strokeBorder(MirrorArt.bg, lineWidth: 2))
                    .offset(x: 2, y: 2)
            }
        }
    }
}

// MARK: - Profile

struct MirrorProfileView: View {
    @ObservedObject var model: MirrorViewModel
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    let onSettings: () -> Void
    let onSaved: () -> Void
    let onExploreProfile: (String) -> Void
    @State private var profileStyle: AnuxeveProfileExpression?
    @State private var profileScene = "classic"
    @State private var profileAtmosphere = "natural"
    // R106 - the cover kebab is a live menu (web parity: Saved / Share /
    // Settings stay reachable from the profile corner).
    @State private var coverKebabOpen = false
    @State private var sharePresented = false
    @State private var shareBody = ""
    @Environment(\.exploreProfileShellAllowsNavigation) private var shellAllowsExploreProfile
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised
    private var soft: Bool { theme == .glass }

    @MainActor private func canPresentExploreProfile() -> Bool {
        shellAllowsExploreProfile() && !coverKebabOpen && !sharePresented
    }

    var body: some View {
        ZStack(alignment: .topTrailing) {
            ScrollView {
                VStack(spacing: 0) {
                    HStack(spacing: 8) {
                        Text("Profile").font(.largeTitle.weight(.semibold))
                            .foregroundStyle(soft ? PulseSoftSurface.ink : MirrorArt.text)
                            .accessibilityAddTraits(.isHeader)
                            .frame(maxWidth: .infinity, alignment: .leading)
                        Button(action: onSettings) {
                            ChatInk.settings.glyph(19)
                                .foregroundStyle(soft ? PulseSoftSurface.accent : MirrorArt.text)
                                .frame(width: 44, height: 44)
                                .background(soft ? PulseSoftSurface.control : MirrorArt.chip, in: Circle())
                                .overlay {
                                    if raised { Circle().strokeBorder(PulseSoftSurface.strongStroke).allowsHitTesting(false) }
                                }
                                .contentShape(Circle())
                        }
                        .buttonStyle(.plain)
                        .accessibilityLabel("Settings")
                    }
                    .padding(.horizontal, 20)
                    .padding(.vertical, 10)
                    MirrorProfileCover(session: session, subject: model.profile?.id, coverPath: model.profile?.coverImage,
                        scene: profileScene, atmosphere: profileAtmosphere, style: profileStyle,
                        onKebab: { coverKebabOpen = true })
                    MirrorProfileIdentity(model: model, session: session, prefs: prefs, profileStyle: profileStyle,
                        updateStyle: { profileStyle = $0 }, updateScene: { profileScene = $0 },
                        updateAtmosphere: { profileAtmosphere = $0 },
                        onSettings: onSettings, onSaved: onSaved, onExploreProfile: onExploreProfile)
                        .environment(\.exploreProfileShellAllowsNavigation, canPresentExploreProfile)
                        .fullProfileNativeAccess(session: session, subject: session.viewer?.id, entry: .owner) {
                            model.profile?.id == session.viewer?.id && !coverKebabOpen && !sharePresented
                        }
                }
                .frame(maxWidth: 560)
                .padding(.bottom, 20)
                .frame(maxWidth: .infinity)
            }
            if coverKebabOpen {
                MirrorProfileKebab(
                    canShare: !MirrorHandleText(model:model,session:session).isEmpty,
                    onDismiss: { coverKebabOpen = false },
                    onSaved: {
                        coverKebabOpen = false
                        onSaved()
                    },
                    onShare: {
                        coverKebabOpen = false
                        guard let owner=session.viewer?.id else{return}
                        let message=ProfileView.shareMessage(handle:MirrorHandleText(model:model,session:session),userId:owner)
                        guard !message.isEmpty else{return}
                        shareBody=message
                        sharePresented=true
                    },
                    onSettings: {
                        coverKebabOpen = false
                        PulseHaptics.tap()
                        onSettings()
                    }
                )
            }
        }
        .background {
            if soft { PulseChatCanvas(.shell).environment(\.colorScheme, .dark) }
        }
        .environment(\.colorScheme, .dark)
        .sheet(isPresented: $sharePresented) {
            ActivityShareSheet(items: [shareBody])
        }
        .onChange(of:session.sessionGeneration){_,_ in
            shareBody="";sharePresented=false
        }
    }
}

/// Profile corner actions open the same native Settings, Saved, and share surfaces.
private struct MirrorProfileKebab: View {
    let canShare: Bool
    let onDismiss: () -> Void
    let onSaved: () -> Void
    let onShare: () -> Void
    let onSettings: () -> Void

    var body: some View {
        ZStack {
            Color.black.opacity(0.001)
                .contentShape(Rectangle())
                .onTapGesture { onDismiss() }
            VStack(alignment: .leading, spacing: 0) {
                MirrorKebabRow(icon: "star", label: "Saved messages", action: onSaved)
                if canShare{MirrorKebabRow(icon:"square.and.arrow.up",label:"Share profile",action:onShare)}
                MirrorKebabRow(icon: "gearshape", label: "Settings", action: onSettings)
            }
            .frame(width: 240)
            .modifier(MirrorSeasonalMenuChrome())
            .padding(.trailing, 12)
            .padding(.top, 60)
            .shadow(color: .black.opacity(0.5), radius: 18, y: 8)
        }
    }
}

/// Cover band with ridges + corner kebab (reference 1 top).
private struct MirrorProfileCover: View {
    let session: PulseSession
    let subject: String?
    let coverPath: String?
    let scene: String
    let atmosphere: String
    let style: AnuxeveProfileExpression?
    let onKebab: () -> Void
    var body: some View {
        ZStack(alignment: .topTrailing) {
            Group {
                if let subject, subject == session.viewer?.id, let coverPath, !coverPath.isEmpty {
                    ProtectedProfileCover(session: session, subject: subject, path: coverPath)
                        .accessibilityLabel("Profile cover picture")
                } else { AnuxeveProfileScene(theme: scene, interactive: style?.layout == "immersive", atmosphere: atmosphere) }
            }
            .frame(height: style?.layout == "immersive" ? 186 : style?.layout == "dynamic" ? 148 : 132)
            .frame(maxWidth: .infinity)
            .modifier(ProfileCoverDepth(layout: style?.layout, mood: style?.mood))
            .clipped()
            Button(action: onKebab) {
                ChatInk.more.glyph(19).foregroundStyle(.white)
                    .frame(width: 44, height: 44)
                    .background(Color.black.opacity(0.55), in: Circle())
                    .contentShape(Circle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Profile menu")
            .accessibilityHint("Saved messages, share profile and settings")
            .padding(12)
        }
    }
}

/// Ringed avatar, name + seal, handle chip, bio, pills, stats, SAVED, ACCOUNT.
private struct MirrorProfileIdentity: View {
    @ObservedObject var model: MirrorViewModel
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    let profileStyle: AnuxeveProfileExpression?
    let updateStyle: (AnuxeveProfileExpression?) -> Void
    let updateScene: (String) -> Void
    let updateAtmosphere: (String) -> Void
    let onSettings: () -> Void
    let onSaved: () -> Void
    let onExploreProfile: (String) -> Void
    // R105 - the escape hatch: the SAME "ui.mirrorAudit" key RootView routes
    // on. Flipping it off here pops the whole mirror instantly (RootView
    // re-renders into the native shell) - nobody gets trapped in the preview.
    @AppStorage(PulseMirrorAuditGate.key) private var mirrorAudit = PulseMirrorAuditGate.defaultValue
    // R106 - the real editor sheet + the sign-out confirmation.
    @State private var editOpen = false
    @State private var signOutArmed = false
    @State private var verifiedProfile: WireVerificationBadge?
    @StateObject private var headerAudio = ProfileHeaderAudio()
    @Environment(\.exploreProfileShellAllowsNavigation) private var shellAllowsExploreProfile

    @MainActor private func canPresentExploreProfile() -> Bool { !editOpen && !signOutArmed }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            MirrorProfileAvatar(model: model, session: session, prefs: prefs, style: profileStyle, verification: verifiedProfile)

            HStack(spacing: 6) {
                Text(model.profile?.name ?? session.viewer?.name ?? "")
                    .font(.title2.weight(.semibold)).foregroundStyle(MirrorArt.text)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityAddTraits(.isHeader)
                ProfileVerifiedNameMark(badge: verifiedProfile)
            }
            .padding(.top, 8)
            .modifier(ProfileVerificationFeed(session: session, subject: session.viewer?.id, update: { verifiedProfile = $0 }))

            let handle = MirrorHandleText(model: model, session: session)
            PremiumProfileHandle(text: handle.isEmpty ? "No handle yet" : "@" + handle,
                enabled: !handle.isEmpty && profileStyle?.nameMotion == true, tint: MirrorArt.accent2)
                .font(.subheadline.weight(.medium)).foregroundStyle(MirrorArt.textSoft)
                .fixedSize(horizontal: false, vertical: true)
                .padding(.top, 4)

            if let owner=session.viewer?.id {
                ProfileHeaderAudioBar(audio:headerAudio,scope:
                    PulseProfileSignedScope(session.sessionGeneration,session.api,viewer:owner,subject:owner))
            }

            if let about = model.profile?.about, !about.isEmpty {
                ProfileBioText(text: about, style: profileStyle?.bioStyle, accent: MirrorArt.accent2,
                    foreground: MirrorArt.textSoft, typeface: profileStyle?.bioFont, useGradient: profileStyle?.bioGradient, animate: profileStyle?.bioAnimated)
                    .padding(.top, 10)
            }

            MirrorProfilePills(
                handle: MirrorHandleText(model: model, session: session),
                userId: session.viewer?.id,
                onEdit: { editOpen = true })

            MirrorSectionLabel(text: "Saved")
            MirrorCard {
                Button(action: onSaved) {
                    MirrorAccountRow(icon: "bookmark", iconTint: MirrorArt.starAmber, title: "Saved messages",
                        subtitle: "Open your saved messages", titleTint: MirrorArt.text)
                }.buttonStyle(.plain)
            }

            MirrorStatsCardView(model: model)
            if let owner = session.viewer?.id {
                AnuxeveMembershipPanel(session: session, subject: owner).id(session.sessionGeneration)
                AnuxeveTrophyShelf(session: session, subject: owner).id(session.sessionGeneration)
                AnuxeveWorldPanel(session: session, subject: owner, onScene: updateScene, onAtmosphere: updateAtmosphere, headerAudio:headerAudio).id(session.sessionGeneration)
                AnuxeveExpressionPanel(session: session, subject: owner, onStyle: updateStyle).id(session.sessionGeneration)
                NativeVoiceBioPanel(session: session, subject: owner).id(session.sessionGeneration)
                NativeProfileSoundtrackPanel(session: session, subject: owner, headerAudio:headerAudio).id(session.sessionGeneration)
            }
            AnuxeveSocialPanel(session: session).id(session.sessionGeneration)
            AnuxeveExplorePanel(session: session, canPresentProfile: canPresentExploreProfile, onProfile: { person in
                guard canPresentExploreProfile(), shellAllowsExploreProfile() else { return }
                onExploreProfile(person.id)
            }).id(session.sessionGeneration)

            MirrorSectionLabel(text: "Settings")
            MirrorCard {
                Button(action: onSettings) {
                    MirrorAccountRow(icon: "gearshape", iconTint: MirrorArt.accent, title: "Settings",
                        subtitle: "Manage this account and device", titleTint: MirrorArt.text)
                }.buttonStyle(.plain)
                Rectangle().fill(MirrorArt.hairline).frame(height: 1)
                Button {
                    PulseHaptics.tap()
                    mirrorAudit = false
                } label: {
                    MirrorAccountRow(icon: "arrow.uturn.backward", iconTint: MirrorArt.accent, title: "Exit artboard preview", subtitle: "Return to the standard layout", titleTint: MirrorArt.text)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Exit artboard preview")
                .accessibilityHint("Turns off the preview and returns to the full app shell")
            }

            MirrorSectionLabel(text: "Account")
            MirrorCard {
                // R106 - Copy account ID is LIVE: real UIPasteboard copy with
                // an honest toast (web parity: title="Copy account ID").
                Button {
                    PulseHaptics.tap()
                    if let id = session.viewer?.id, !id.isEmpty {
                        UIPasteboard.general.string = id
                        session.toasts.show("Account ID copied")
                    } else {
                        session.toasts.show("Account ID unavailable - try again in a moment.")
                    }
                } label: {
                    MirrorAccountRow(icon: "touchid", iconTint: MirrorArt.textSoft, title: "Copy account ID", subtitle: session.viewer?.id ?? "", titleTint: MirrorArt.text)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Copy account ID")
                .accessibilityHint("Copies your account ID to the clipboard")
                Rectangle().fill(MirrorArt.hairline).frame(height: 1)
                // R106 - Sign out is LIVE: confirmation dialog parity with the
                // native profile (destructive button + honest message), then
                // the REAL sign-out sequence - session.stop + prefs.setViewer,
                // and the preview gate turns off with it (the subtitle's
                // promise "Return to the welcome screen" is now true).
                Button {
                    PulseHaptics.tap()
                    signOutArmed = true
                } label: {
                    MirrorAccountRow(icon: "rectangle.portrait.and.arrow.right", iconTint: MirrorArt.red, title: "Sign out", subtitle: "Return to the welcome screen - nothing is deleted", titleTint: MirrorArt.red)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Sign out")
                .accessibilityHint("Asks for confirmation, then returns to the welcome screen")
            }
        }
        .padding(.horizontal, 20)
        .sheet(isPresented: $editOpen) {
            ProfileEditView(session: session, prefs: prefs)
        }
        .confirmationDialog("Sign out of this account?", isPresented: $signOutArmed, titleVisibility: .visible) {
            Button("Sign out", role: .destructive) {
                PulseHaptics.tap()
                Task {
                    if await session.signOutCurrent(using: prefs) { mirrorAudit = false }
                }
            }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("You'll return to onboarding and can pick or create another identity. The artboard preview turns off with it.")
        }
    }
}

@MainActor
private func MirrorHandleText(model: MirrorViewModel, session: PulseSession) -> String {
    if let profile=model.profile,profile.id==session.viewer?.id,let handle=profile.username,!handle.isEmpty{return handle}
    if let viewerHandle = session.viewer?.username, !viewerHandle.isEmpty { return viewerHandle }
    return ""
}

/// The ringed 84dp avatar with presence dot, overlapping the cover.
private struct MirrorProfileAvatar: View {
    @ObservedObject var model: MirrorViewModel
    @ObservedObject var session: PulseSession
    @ObservedObject var prefs: PulsePrefs
    let style: AnuxeveProfileExpression?
    let verification: WireVerificationBadge?

    var body: some View {
        let gradient = MirrorArt.avatarGradient(model.profile?.color ?? session.viewer?.color)
        CurrentOwnerPresence(session:session,prefs:prefs){presence in
        ZStack(alignment: .bottomTrailing) {
            Circle()
                .fill(LinearGradient(colors: gradient, startPoint: .topLeading, endPoint: .bottomTrailing))
                .frame(width: 92, height: 92)
                .overlay(Circle().fill(MirrorArt.gapInk).frame(width: 87, height: 87))
                .overlay {
                    PulseAvatar(name: model.profile?.name ?? session.viewer?.name ?? "You",
                        color: PulseTheme.color(named: model.profile?.color ?? session.viewer?.color),
                        photoPath: model.profile?.avatar ?? session.viewer?.avatar,
                        online: false, size: 85, subject: model.profile?.id ?? session.viewer?.id)
                }
                .overlay { ProfileAvatarAura(style: style) }
                .overlay { ProfileVerificationRim(badge: verification) }
            if presence.showsDot {
                Circle()
                    .fill(presence.online ? MirrorArt.presenceOnline : MirrorArt.presenceOffline)
                    .frame(width: 22, height: 22)
                    .overlay(Circle().strokeBorder(MirrorArt.bg, lineWidth: 3))
                    .offset(x: 2, y: 2)
                    .accessibilityHidden(true)
            }
        }
        .accessibilityLabel(presence.label)
        }
        .offset(y: -44)
        .padding(.bottom, -30)
    }
}

/// R106 - Edit profile (ember pill, opens the REAL ProfileEditView sheet) +
/// Share (glass pill, ShareLink with the same message format as the native
/// profile: "Find me on Pulse - @handle" + the user deep link).
private struct MirrorProfilePills: View {
    let handle: String
    let userId: String?
    let onEdit: () -> Void

    var body: some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 8) { actions }.fixedSize(horizontal: true, vertical: false)
            VStack(alignment: .leading, spacing: 7) { actions }
        }
        .padding(.top, 12)
    }

    @ViewBuilder private var actions: some View {
        Button(action: onEdit) { action("Edit profile", icon: "pencil", primary: true) }
            .buttonStyle(.plain)
        if !handle.isEmpty, userId != nil {
            ShareLink(item: ProfileView.shareMessage(handle: handle, userId: userId)) {
                action("Share profile", icon: "square.and.arrow.up", primary: false)
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Share profile, find me on Pulse at \(handle)")
        }
    }

    private func action(_ title: String, icon: String, primary: Bool) -> some View {
        let shape = RoundedRectangle(cornerRadius: 14)
        return Label(title, systemImage: icon)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(primary ? MirrorArt.pillInk : MirrorArt.text)
            .padding(.horizontal, 14)
            .padding(.vertical, 6)
            .frame(minHeight: 44)
            .background(primary ? MirrorArt.accent2 : MirrorArt.chip, in: shape)
            .contentShape(shape)
    }
}

private struct MirrorStatsCardView: View {
    @ObservedObject var model: MirrorViewModel
    @Environment(\.dynamicTypeSize) private var textSize
    @Environment(\.pulseBotanicalTheme) private var theme
    @Environment(\.pulseRaisedContrast) private var raised

    var body: some View {
        let soft = theme == .glass
        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), alignment: .leading), count: textSize >= .xxxLarge ? 1 : 2),
                  alignment: .leading, spacing: 12) {
            stat("Messages", model.stats?.messages.map { String($0) })
            stat("Chats", model.stats?.chats.map { String($0) })
            stat("Coins", model.coins.map { String($0) })
            stat("Joined", MirrorSince.short(model.stats?.joinedAt))
        }
        .padding(14)
        .background(soft ? PulseSoftSurface.panel : MirrorArt.panel, in: RoundedRectangle(cornerRadius: 18))
        .overlay {
            if raised {
                RoundedRectangle(cornerRadius: 18).strokeBorder(soft ? PulseSoftSurface.strongStroke : Color.white.opacity(0.7))
                    .allowsHitTesting(false)
            }
        }
        .padding(.top, 14)
    }

    private func stat(_ label: String, _ value: String?) -> some View {
        let display = value.flatMap { $0.isEmpty ? nil : $0 }
        return VStack(alignment: .leading, spacing: 3) {
            Text(label).font(.footnote).foregroundStyle(MirrorArt.textSoft)
            Text(display ?? "—").font(.body.weight(.semibold)).foregroundStyle(MirrorArt.text)
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityValue(display ?? "Unavailable")
    }
}

/// Panel card shell with the hairline border.
private struct MirrorCard<Content: View>: View {
    @ViewBuilder let content: Content

    var body: some View {
        VStack(spacing: 0) { content }
            .overlay(RoundedRectangle(cornerRadius: 20).strokeBorder(MirrorArt.hairline))
            .background(MirrorArt.panel)
            .clipShape(RoundedRectangle(cornerRadius: 20))
    }
}

struct MirrorRidges: View {
    var body: some View {
        Canvas { context, size in
            context.fill(Path(CGRect(origin: .zero, size: size)), with: .linearGradient(Gradient(colors: [MirrorArt.sceneTop, MirrorArt.ridgeFloor]), startPoint: .zero, endPoint: CGPoint(x: 0, y: size.height)))
            var y: CGFloat = 0
            while y < size.height {
                var line = Path()
                line.move(to: CGPoint(x: 0, y: y))
                line.addLine(to: CGPoint(x: size.width, y: y))
                context.stroke(line, with: .color(.white.opacity(0.05)), lineWidth: 1)
                y += 6
            }
        }
    }
}

struct MirrorStatCell: View {
    let value: String
    let label: String
    let tint: Color
    var small = false
    init(value: String, label: String, tint: Color, small: Bool = false) {
        self.value = value; self.label = label; self.tint = tint; self.small = small
    }
    var body: some View {
        VStack(spacing: 3) {
            Text(value).font(.system(size: small ? 15 : 17, weight: .bold)).foregroundColor(tint).lineLimit(1)
            Text(label).font(.system(size: 10, weight: .medium)).foregroundColor(MirrorArt.dim)
        }
        .frame(maxWidth: .infinity)
    }
}

struct MirrorSectionLabel: View {
    let text: String
    var body: some View {
        Text(text).font(.system(size: 11, weight: .bold)).foregroundColor(MirrorArt.faint)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.leading, 4).padding(.top, 18).padding(.bottom, 8)
    }
}

struct MirrorAccountRow: View {
    let icon: String
    let iconTint: Color
    let title: String
    let subtitle: String
    let titleTint: Color
    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon).font(.system(size: 17)).foregroundColor(iconTint)
                .frame(width: 44, height: 44).background(MirrorArt.chip).clipShape(Circle())
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.body.weight(.medium)).foregroundColor(titleTint)
                Text(subtitle).font(.footnote).foregroundColor(MirrorArt.dim).fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 4)
            ChatInk.chevronRight.glyph(14).foregroundStyle(MirrorArt.faint)
        }
        .padding(.horizontal, 14).padding(.vertical, 12)
    }
}

enum MirrorSince {
    static func short(_ iso: String?) -> String {
        guard let iso, let date = MirrorISO.parse(iso) else { return "" }
        let f = DateFormatter(); f.dateFormat = "MMM yyyy"; return f.string(from: date)
    }
}

// MARK: - Dock

struct MirrorDock: View {
    let active: PulseTab?
    let unread: Int
    let onTab: (PulseTab) -> Void
    let onUpdates: () -> Void

    private let calls = PulseNavDestination(tab: .calls, label: "Calls", icon: "phone", filled: "phone.fill")
    private let updates = PulseNavDestination(tab: .hub, label: "Updates", icon: "globe.americas", filled: "globe.americas")
    private let stops: [Color] = [Color(red: 0.98, green: 0.62, blue: 0.35), Color(red: 0.95, green: 0.39, blue: 0.16)]

    var body: some View {
        HStack(spacing: 6) {
            HStack(spacing: 0) {
                MirrorDockItem(destination: PulseNavDestinations.chats, style: .classic, label: "Chats",
                               active: active == .chats, badge: unread) { onTab(.chats) }
                MirrorDockItem(destination: calls, style: .classic, label: "Calls",
                               active: active == .calls, badge: 0) { onTab(.calls) }
                MirrorDockItem(destination: updates, style: .classic, label: "Updates",
                               active: active == nil, badge: 0, orbit: true, action: onUpdates)
                MirrorDockItem(destination: PulseNavDestinations.contacts, style: .classic, label: "Explore",
                               active: active == .contacts, badge: 0) { onTab(.contacts) }
            }
            .padding(2)
            .background(MirrorArt.panel, in: Capsule())
            .overlay { Capsule().strokeBorder(MirrorArt.hairline, lineWidth: 1).allowsHitTesting(false) }

            Button { onTab(.profile) } label: {
                Image(systemName: "person.crop.circle")
                    .font(.system(size: 21, weight: .medium))
                    .foregroundStyle(.white)
                    .frame(width: 46, height: 46)
                    .background(LinearGradient(colors: stops, startPoint: .topLeading, endPoint: .bottomTrailing), in: Circle())
            }
            .buttonStyle(.plain)
            .accessibilityLabel("Profile")
            .accessibilityAddTraits(active == .profile ? .isSelected : [])
        }
        .frame(maxWidth: 272)
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
    }
}

struct MirrorDockItem: View {
    let destination: PulseNavDestination
    let style: PulseDockIconStyle
    let label: String
    let active: Bool
    let badge: Int
    var orbit = false
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(spacing: 2) {
                ZStack(alignment: .topTrailing) {
                    let ink = active ? MirrorArt.text : MirrorArt.dim
                    if orbit {
                        ZStack {
                            Circle().strokeBorder(ink, lineWidth: 1.5).frame(width: 16, height: 16)
                            Ellipse().strokeBorder(ink, lineWidth: 1.4).frame(width: 24, height: 8)
                                .rotationEffect(.degrees(-32))
                        }
                        .frame(width: 23, height: 20)
                    } else {
                        Image(systemName: destination.artboardSymbol(style))
                            .font(.system(size: 18)).foregroundColor(ink)
                    }
                    if badge > 0 {
                        Text(badge > 99 ? "99+" : "\(badge)")
                            .font(.system(size: 10, weight: .bold)).foregroundColor(.white)
                            .padding(.horizontal, 3).frame(minWidth: 16, minHeight: 16).background(LinearGradient(colors: [MirrorArt.badgeTop, MirrorArt.badgeDeep], startPoint: .leading, endPoint: .trailing))
                            .clipShape(Circle())
                            .offset(x: 5, y: -3)
                    }
                }
                Text(label).font(.caption2.weight(active ? .semibold : .medium)).lineLimit(1).minimumScaleFactor(0.75).foregroundColor(active ? MirrorArt.text : MirrorArt.dim)
            }
            .frame(maxWidth: .infinity, minHeight: 46)
            .background(active ? Color.white.opacity(0.08) : .clear, in: Capsule())
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .accessibilityLabel(Text(label))
        .accessibilityAddTraits(active ? .isSelected : [])
        .accessibilityValue(badge == 0 ? "" : label == "Alerts" ? (badge == 1 ? "1 pending connection request" : "\(badge) pending connection requests") : "\(badge) unread chats")
    }
}

// MARK: - Room (R63 - the web chat-room.tsx conversion)

/// One render unit of the room list (web ClusterItem parity).
private enum MirrorRoomEntry {
    case day(key: String, label: String)
    case stamp(key: String, iso: String)
    case message(key: String, message: WireChatMessage, head: Bool)

    var id: String {
        switch self {
        case .day(let key, _): return key
        case .stamp(let key, _): return key
        case .message(let key, _, _): return key
        }
    }
}

private enum MirrorCluster {
    /// web CLUSTER_WINDOW_MS = 5 minutes.
    static let window: TimeInterval = 5 * 60

    static func entries(_ messages: [WireChatMessage]) -> [MirrorRoomEntry] {
        var out: [MirrorRoomEntry] = []
        var prev: WireChatMessage?
        var dayKey: String?
        let cal = Calendar.current
        var seq = 0
        for m in messages {
            let head: Bool
            if let p = prev {
                let gap = (MirrorISO.parse(m.createdAt) ?? Date.distantPast)
                    .timeIntervalSince(MirrorISO.parse(p.createdAt) ?? Date.distantPast)
                let dayBreak = !cal.isDate(MirrorISO.parse(p.createdAt) ?? Date.distantPast,
                                           inSameDayAs: MirrorISO.parse(m.createdAt) ?? Date.distantPast)
                head = dayBreak || p.senderId != m.senderId || abs(gap) > window
            } else {
                head = true
            }
            if head {
                let date = MirrorISO.parse(m.createdAt) ?? Date()
                let key = cal.dateComponents([.year, .month, .day], from: date).description
                if key != dayKey {
                    out.append(.day(key: "day-\(seq)", label: MirrorRoomDay.short(m.createdAt)))
                    dayKey = key
                }
                out.append(.stamp(key: "stamp-\(seq)", iso: m.createdAt))
            }
            seq += 1
            out.append(.message(key: m.id, message: m, head: head))
            prev = m
        }
        return out
    }
}

private enum MirrorRoomDay {
    static func short(_ iso: String) -> String {
        guard let date = MirrorISO.parse(iso) else { return "" }
        let cal = Calendar.current
        if cal.isDateInToday(date) { return "Today" }
        if cal.isDateInYesterday(date) { return "Yesterday" }
        return MirrorISO.day.string(from: date)
    }
}

private enum MirrorBubbleText {
    /// web BubbleText: **bold**, *italic*, ~~strike~~, `code`, @mentions, links.
    static func make(_ content: String, mine: Bool, memberNames: [String]) -> AttributedString {
        var out = AttributedString()
        let ink = mine ? MirrorArt.onBubbleOut : MirrorArt.text
        let mentionBg = mine ? MirrorArt.onBubbleOut.opacity(0.10) : MirrorArt.accent2.opacity(0.15)
        let warm = mine ? Color(red: 0x9A/255, green: 0x4E/255, blue: 0x06/255) : MirrorArt.accent2
        var rest = Substring(content)
        while !rest.isEmpty {
            // mentions first (web buildMentionRuns order)
            var mentionName: String?
            if rest.hasPrefix("@") {
                let lowered = rest.dropFirst().lowercased()
                mentionName = memberNames
                    .filter { !$0.isEmpty && lowered.hasPrefix($0.lowercased()) }
                    .max(by: { $0.count < $1.count })
            }
            if let name = mentionName {
                var span = AttributedString("@" + rest.dropFirst().prefix(name.count))
                span.backgroundColor = mentionBg
                span.foregroundColor = warm
                span.font = .system(size: 15, weight: .semibold)
                out += span
                rest = rest.dropFirst(1 + name.count)
                continue
            }
            // markdown tokens
            let tokens: [(String, Font.Weight?, Bool?, Bool?, Color?)] = [
                ("**", .bold, nil, nil, ink), ("~~", nil, true, nil, ink.opacity(0.8)),
                ("`", nil, nil, nil, ink), ("*", .regular, nil, true, ink), ("_", .regular, nil, true, ink),
            ]
            var matched = false
            for (marker, weight, strike, italic, tint) in tokens {
                let body = rest.dropFirst(marker.count)
                if rest.hasPrefix(marker), let end = body.range(of: marker) {
                    let innerText = body[..<(end.lowerBound)]
                    if !innerText.isEmpty {
                        var span = AttributedString(String(innerText))
                        var font: Font = .system(size: 15)
                        if weight == .bold { font = .system(size: 15, weight: .bold) }
                        if italic == true { font = font.italic() }
                        span.font = font
                        if strike == true { span.strikethroughStyle = .single }
                        if marker == "`" { span.backgroundColor = Color.black.opacity(0.3); span.font = .system(size: 12.5, design: .monospaced) }
                        span.foregroundColor = tint ?? ink
                        out += span
                        rest = body[(end.upperBound)...]
                        matched = true
                        break
                    }
                }
            }
            if matched { continue }
            // links
            if let range = rest.range(of: #"https?://\S+|www\.\S+"#, options: .regularExpression) {
                if range.lowerBound > rest.startIndex {
                    var plain = AttributedString(String(rest[..<(range.lowerBound)]))
                    plain.foregroundColor = ink
                    plain.font = .system(size: 15)
                    out += plain
                }
                var link = AttributedString(String(rest[range]))
                link.foregroundColor = warm
                link.underlineStyle = .single
                link.font = .system(size: 15)
                out += link
                rest = rest[(range.upperBound)...]
                continue
            }
            // plain run to end
            var plain = AttributedString(String(rest))
            plain.foregroundColor = ink
            plain.font = .system(size: 15)
            out += plain
            rest = rest[rest.endIndex...]
        }
        return out
    }
}

@MainActor
/// Keeps one UIKit editor mounted when the action rail changes position.
private struct MirrorComposerLayout: Layout {
    let largeText: Bool
    private let action: CGFloat = 44
    private let gap: CGFloat = 4

    private func metrics(_ width: CGFloat, _ parts: Subviews) -> (rail: Bool, editor: CGSize) {
        let inline = max(0, width - action * 2 - gap * 2)
        let rail = inline < (largeText ? 188 : 104)
        let editor = parts[1].sizeThatFits(ProposedViewSize(width: rail ? width : inline, height: nil))
        return (rail, editor)
    }

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        guard subviews.count == 3 else { return .zero }
        let width = proposal.width.flatMap { $0.isFinite ? $0 : nil } ?? 264
        guard width > 0 else { return .zero }
        let measured = metrics(width, subviews)
        return CGSize(width: width, height: measured.rail
            ? measured.editor.height + gap + action : max(action, measured.editor.height))
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        guard subviews.count == 3, bounds.width > 0 else { return }
        let measured = metrics(bounds.width, subviews)
        // SwiftUI mirrors custom-layout positions for right-to-left locales.
        func place(_ index: Int, x: CGFloat, y: CGFloat, width: CGFloat, height: CGFloat) {
            subviews[index].place(at: CGPoint(x: bounds.minX + x, y: bounds.minY + y),
                                 anchor: .topLeading, proposal: ProposedViewSize(width: width, height: height))
        }
        if measured.rail {
            place(1, x: 0, y: 0, width: bounds.width, height: measured.editor.height)
            let y = bounds.height - action
            let actionWidth = min(action, bounds.width / 2)
            place(0, x: 0, y: y, width: actionWidth, height: action)
            place(2, x: bounds.width - actionWidth, y: y, width: actionWidth, height: action)
        } else {
            place(0, x: 0, y: bounds.height - action, width: action, height: action)
            place(1, x: action + gap, y: bounds.height - measured.editor.height,
                  width: max(0, bounds.width - action * 2 - gap * 2), height: measured.editor.height)
            place(2, x: bounds.width - action, y: bounds.height - action, width: action, height: action)
        }
    }
}

/// Reflows the call actions without duplicating the signed presence view.
private struct MirrorChatHeaderLayout: Layout {
    let minimumIdentityWidth: CGFloat
    private let gap: CGFloat = 4

    private struct HeaderParts {
        let back: CGSize
        let identity: CGSize
        let actions: CGSize
        let stacked: Bool
        var primaryHeight: CGFloat { max(back.height, identity.height) }
    }

    private func measure(_ parts: Subviews, width: CGFloat) -> HeaderParts {
        let back = parts[0].sizeThatFits(ProposedViewSize(width: width, height: nil))
        let actions = parts[2].sizeThatFits(ProposedViewSize(width: width, height: nil))
        let inline = max(0, width - back.width - actions.width - 2 * gap)
        let stacked = inline < minimumIdentityWidth
        let available = stacked ? max(0, width - back.width - gap) : inline
        let text = parts[1].sizeThatFits(ProposedViewSize(width: available, height: nil))
        return HeaderParts(back: back, identity: CGSize(width: available, height: text.height), actions: actions, stacked: stacked)
    }

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        guard subviews.count == 3 else { return .zero }
        let width = proposal.width.flatMap { $0.isFinite ? $0 : nil } ?? 360
        guard width > 0 else { return .zero }
        let parts = measure(subviews, width: width)
        let height = parts.stacked ? parts.primaryHeight + gap + parts.actions.height : max(parts.primaryHeight, parts.actions.height)
        return CGSize(width: width, height: max(56, height))
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        guard subviews.count == 3, bounds.width > 0 else { return }
        let parts = measure(subviews, width: bounds.width)
        let upper = parts.stacked ? parts.primaryHeight : bounds.height
        func place(_ index: Int, size: CGSize, x: CGFloat, y: CGFloat) {
            subviews[index].place(at: CGPoint(x: bounds.minX + x, y: bounds.minY + y),
                                 anchor: .topLeading, proposal: ProposedViewSize(width: size.width, height: size.height))
        }
        place(0, size: parts.back, x: 0, y: (upper - parts.back.height) / 2)
        place(1, size: parts.identity, x: min(parts.back.width + gap, bounds.width), y: (upper - parts.identity.height) / 2)
        place(2, size: parts.actions, x: max(0, bounds.width - parts.actions.width),
              y: parts.stacked ? bounds.height - parts.actions.height : (bounds.height - parts.actions.height) / 2)
    }
}

private struct MirrorRoomCanvasSize: PreferenceKey {
    static let defaultValue = CGSize.zero
    static func reduce(value: inout CGSize, nextValue: () -> CGSize) {
        let next = nextValue()
        if next.width > 0, next.height > 0 { value = next }
    }
}

/// A proof is a short-lived permission to display a name on one message, not an
/// identity to attach to a mask. Never write these strings back into the timeline.
private struct MirrorMaskWindow: Equatable {
    let signed: PulseProfileSignedScope
    let storage: ObjectIdentifier
    let visit: UUID
    let references: [WireMaskRevealReference]
}

@MainActor
private final class MirrorMaskProofs: ObservableObject {
    @Published private var names: [WireMaskRevealReference: String] = [:]
    private var deadline: ContinuousClock.Instant?
    private var watch: UUID?
    private var window: MirrorMaskWindow?
    private var revision = UUID()
    private var permitted = false
    private var observation: AnyCancellable?
    private var expiry: Task<Void, Never>?

    private func clear() {
        expiry?.cancel()
        expiry = nil
        deadline = nil
        if !names.isEmpty { names = [:] }
    }

    private func allow(_ value: Bool) {
        if permitted != value { revision = UUID() }
        permitted = value
        if !value { clear() }
    }

    private func close() {
        watch = nil
        observation?.cancel()
        observation = nil
        window = nil
        allow(false)
    }

    func name(_ reference: WireMaskRevealReference, in current: MirrorMaskWindow?) -> String? {
        guard let current, window == current, permitted, let deadline, deadline > ContinuousClock().now else { return nil }
        return names[reference]
    }

    func follow(_ target: MirrorMaskWindow?, session: PulseSession) async {
        guard !Task.isCancelled else { return }
        close()
        guard let target, let store = session.store, ObjectIdentifier(store) == target.storage,
              let scope = ReviewedRoomMediaScope(session: session, room: target.signed.subject, visit: target.visit),
              scope.signed == target.signed else { return }
        let room = scope.room, owner = scope.signed.owner
        let token = UUID()
        window = target
        watch = token
        defer { if watch == token { close() } }
        observation = store.observeMaskRoomAccess(room: room, viewer: owner)
            .removeDuplicates().receive(on: DispatchQueue.main)
            .sink(receiveCompletion: { [weak self] _ in
                if self?.watch == token { self?.allow(false) }
            }, receiveValue: { [weak self] allowed in
                if self?.watch == token { self?.allow(allowed) }
            })
        allow((try? store.permitsMaskAttribution(room: room, viewer: owner)) == true)
        // Don't request account names for rows merely passing during a fling.
        do { try await Task.sleep(for: .milliseconds(300)) } catch { return }
        while watch == token, !Task.isCancelled, scope.currentStore(session, requireVisible: true) === store {
            if permitted {
                let access = revision
                let until = ContinuousClock().now.advanced(by: .seconds(24))
                do {
                    let proofs = try await session.api.nativeMaskRevealProofs(conversationId: room, references: target.references)
                    try Task.checkCancellation()
                    guard watch == token, scope.currentStore(session, requireVisible: true) === store else { return }
                    guard permitted, revision == access, until > ContinuousClock().now,
                          try store.permitsMaskAttribution(room: room, viewer: owner) else {
                        clear()
                        try await Task.sleep(for: .seconds(2))
                        continue
                    }
                    let expected = Set(target.references)
                    var exact: [WireMaskRevealReference: String] = [:]
                    for proof in proofs {
                        let ref = WireMaskRevealReference(messageId: proof.messageId, sessionId: proof.sessionId)
                        guard expected.contains(ref), let saved = try store.message(id: ref.messageId),
                              saved.conversationId == room, saved.permitsMaskName(for: ref.sessionId) else { continue }
                        exact[ref] = proof.authorName
                    }
                    expiry?.cancel()
                    deadline = until
                    names = exact
                    expiry = Task { [weak self] in
                        do { try await ContinuousClock().sleep(until: until) } catch { return }
                        if self?.watch == token && self?.deadline == until { self?.clear() }
                    }
                } catch {
                    guard watch == token, !Task.isCancelled else { return }
                    clear()
                }
            }
            do { try await Task.sleep(for: .seconds(20)) } catch { return }
        }
    }
}

struct MirrorRoomView: View {
    let row: MirrorViewModel.MirrorRow
    @ObservedObject var session: PulseSession
    let onBack: () -> Void
    let onMaskControls: (WireConversationSummary) -> Void
    // Recovering a held named draft must not transfer it to the masked composer.
    private enum MaskReviewAction {
        case check
        case retry(PulsePendingMaskStart)
        case end(WireNativeMaskSession)
    }
    private struct MaskReview {
        let id = UUID()
        let scope: ReviewedRoomMediaScope
        let action: MaskReviewAction
        let allowRouting: Bool
    }
    @State private var maskReview: MaskReview?
    @State private var maskDecision: MaskReview?
    @StateObject private var visibleMaskProofs = MirrorMaskProofs()
    @State private var maskHeldHere = false
    @State private var dmRetired = false
    @State private var readVisitID = UUID()
    @State private var isReadingTail = false
    @State private var visibleReadIDs: Set<String> = []
    @State private var didInitialScroll = false
    @State private var readRevision = 0
    @Environment(\.dynamicTypeSize) private var roomTextSize
    @Environment(\.pulseRaisedContrast) private var roomHighContrast
    @Environment(\.scenePhase) private var scenePhase
    // Section 15 reduced-motion: the tray's spring dismissals gate through it.
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @StateObject private var roomOperations = PulseRoomOperations()
    @State private var refreshRevision = 0
    @State private var loadError: String?
    @State private var messages: [WireChatMessage] = []
    @State private var historyWindow = PulseHistoryWindow()
    @State private var historySeeded = false
    @State private var historyTask: Task<Void, Never>?
    @State private var historyGeneration = UUID()
    @State private var olderHistoryError: String?
    @State private var historyScrollAnchor: MirrorQuoteJump?
    @State private var mirrorTopics: [WireTopic] = []
    @State private var selectedTopicId: String?
    @State private var topicSigner: ReviewedRoomMediaScope?
    @State private var topicReadTicket = UUID()
    @State private var topicRailRevision = 0
    @StateObject private var topicOperations = PulseRoomOperations()
    @State private var topicCreateInFlight = false

    private var topicMessages: [WireChatMessage] {
        messages.filter { message in
            message.parentId == nil && (selectedTopicId == nil || message.topicId == selectedTopicId)
        }
    }
    @State private var memberNames: [String] = []
    @State private var memberRows: [WireConversationMember] = []
    @StateObject private var deliveryMotion=RoomDeliveryMotionState()
    @StateObject private var ownDeletion=RoomOwnDeletePresentation()
    @State private var deleteOwnTarget:String?
    private var deletePresentationScope:String{"\(session.sessionGeneration)|\(row.id)|\(scenePhase)"}
    @AppStorage(PulsePrefs.reducedMotionKey) private var appMotionReduced=false
    @AppStorage(PulsePrefs.readReceiptsKey) private var receiptVisibility = false
    private var motionScope:String? {
        guard session.ready,session.isForeground,session.connected,scenePhase == .active,
              session.ownsRoomReadVisit(conversationId:row.id,entryID:readVisitID),
              !menuOpen,!trayOpen,activeSheet==nil,roomThemeReview==nil,pendingRoomTheme==nil,
              deleteOwnTarget==nil,!appMotionReduced,!reduceMotion else{return nil}
        return "\(session.sessionGeneration)|\(row.id)"
    }
    private var visibleMaskWindow: MirrorMaskWindow? {
        guard row.isGroup, row.id.hasPrefix("g_"), scenePhase == .active, session.isForeground,
              session.ready, session.activeRoomId == row.id, !visibleReadIDs.isEmpty,
              !trayOpen, !menuOpen, roomThemeVisible, pendingRoomTheme == nil, roomThemeReview == nil,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID) else { return nil }
        var seen = Set<String>()
        var refs: [WireMaskRevealReference] = []
        for message in messages where visibleReadIDs.contains(message.id) && message.conversationId == row.id {
            if let ref = maskReference(message), seen.insert(ref.messageId).inserted { refs.append(ref) }
            if let ref = quoteMaskReference(message), seen.insert(ref.messageId).inserted { refs.append(ref) }
            if refs.count >= 64 { break }
        }
        guard !refs.isEmpty else { return nil }
        return MirrorMaskWindow(signed: scope.signed, storage: scope.storage, visit: readVisitID, references: Array(refs.prefix(64)))
    }

    private func maskReference(_ message: WireChatMessage) -> WireMaskRevealReference? {
        guard message.conversationId == row.id, let mask = message.mask, message.permitsMaskName(for: mask.id) else { return nil }
        return WireMaskRevealReference(messageId: message.id, sessionId: mask.id)
    }

    private func quoteMaskReference(_ message: WireChatMessage) -> WireMaskRevealReference? {
        guard message.conversationId == row.id, message.deletedAt == nil, message.viewOnce != true,
              PulseRemediationLogic.isAlive(message.expiresAt), let quote = message.replyTo, quote.quoteVersion == 1,
              quote.deleted != true, quote.viewOnce != true, PulseRemediationLogic.isAlive(quote.expiresAt),
              let mask = quote.maskSessionId, let source = messages.first(where: { $0.id == quote.id }),
              source.mask?.id == mask else { return nil }
        return maskReference(source)
    }

    private var maskProofMonitor: some View {
        let window = visibleMaskWindow
        return Color.clear.allowsHitTesting(false).accessibilityHidden(true)
            .task(id: window) { await visibleMaskProofs.follow(window, session: session) }
    }

    private var motionRows:[RoomMotionCarrier]{WireChatMessage.roomMotionCarriers(messages,viewer:session.viewer?.id)}

    private var roomThemeVisible: Bool {
        !dmRetired && !recording && activeSheet == nil && !cameraOpen && !docPickerOpen && !photoPickerOpen &&
            cameraReview == nil && fileReview == nil && photoReview == nil && oneTimeRequest == nil &&
            oneTimeTarget == nil && threadPresentation == nil && quoteDestination == nil && quoteOpenRequest == nil &&
            !roomOperations.pending.contains("open-thread") && deleteOwnTarget == nil && maskReview == nil && maskDecision == nil
    }
    private var roomSoundWord: SoundWordPlaybackScope {
        let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID)
        return SoundWordPlaybackScope(
            allowsControls: scope != nil && roomThemeVisible && !menuOpen && !trayOpen &&
                roomThemeReview == nil && pendingRoomTheme == nil,
            stillCurrent: {
                scope?.currentStore(session, requireVisible: true) != nil && roomThemeVisible &&
                    !menuOpen && !trayOpen && roomThemeReview == nil && pendingRoomTheme == nil &&
                    session.ownsSoundWordPresentation(roomId: row.id, presentationId: readVisitID)
            })
    }
    /// Attach the same exact foreground reader as SoundWord to live Magic rows, not draft auditions.
    private var roomMagicReader: ThreadMagicReaderScope {
        let reader = roomSoundWord
        return ThreadMagicReaderScope(generation: readVisitID, shown: reader.allowsControls,
                                      stillCurrent: reader.stillCurrent, accountGeneration: session.sessionGeneration)
    }

    @State private var receiptMembersRefresh = PulseCoalescedRefresh()
    @StateObject private var privacyEvidence = PulseRoomPrivacyEvidence()
    @State private var oneTimeTarget: MediaLightboxTarget?
    @State private var oneTimeMessageID: String?
    @State private var oneTimeRequest: UUID?
    @State private var oneTimeTask: Task<Void, Never>?
    @State private var draftText = ""
    @State private var draftJournal: PulseDraftJournal?
    @State private var draftTreatmentStore: ObjectIdentifier?
    @State private var draftTreatmentGateway: URL?
    @State private var savedTreatment: PulseComposerTreatment?
    @State private var treatmentReady = false
    @State private var treatmentNeedsReview = false
    @State private var treatmentIssue: String?
    private struct PlainTreatmentReview { let marker: PulseComposerTreatment? }
    @State private var plainTreatmentReview: PlainTreatmentReview?
    private var draft: String {
        get { draftText }
        nonmutating set {
            draftText = newValue
            guard let draftJournal else { return }
            let write = draftJournal.submit(newValue, revision: DispatchTime.now().uptimeNanoseconds)
            Task {
                do { try await write.value }
                catch { session.toasts.show("Draft save needs attention. " + error.localizedDescription) }
            }
        }
    }
    // R64 - room kebab + sheets + the composer focus ring
    @State private var menuOpen = false
    @State private var activeSheet: MirrorRoomSheet?
    @State private var roomThemeReview: RoomThemeReviewPresentation?
    @State private var pendingRoomTheme: ReviewedRoomMediaScope?
    @State private var reactionGalleryScope: ReviewedRoomMediaScope?
    @State private var richReview: ReviewedRoomMediaScope?
    @State private var locationReview: ReviewedRoomMediaScope?
    @State private var replyReview: ReviewedRoomMediaScope?
    @State private var threadPresentation: MirrorThreadDestination?
    @State private var quoteDestination: MirrorQuoteReview?
    @State private var searchRoomScope: ReviewedRoomMediaScope?
    @State private var pinnedRoomScope: ReviewedRoomMediaScope?
    @State private var pendingRoomFocus: MirrorQuoteReview?
    @State private var quoteOpenRequest: UUID?
    @State private var quoteOpenTask: Task<Void, Never>?
    @State private var quoteJump: MirrorQuoteJump?
    @State private var threadReplyCounts: [String: Int] = [:]
    @State private var signedThreadCounts: [String: Int] = [:]
    @State private var countWatch = UUID()
    @State private var nextThreadCountExpiry: Date?
    @State private var threadReplyObserver: AnyCancellable?
    @State private var threadCountScope: ReviewedRoomMediaScope?

    private struct MirrorThreadDestination: Identifiable {
        let id = UUID()
        let room: WireConversationSummary
        let root: WireChatMessage
        let scope: ReviewedRoomMediaScope
        let initialReply: String?
        let authority = PulseReadAuthority()

        init(room: WireConversationSummary, root: WireChatMessage, scope: ReviewedRoomMediaScope, initialReply: String? = nil) {
            self.room = room; self.root = root; self.scope = scope; self.initialReply = initialReply
        }
    }

    private struct MirrorQuoteReview: Identifiable {
        let id = UUID()
        let roomView: ReviewedRoomMediaScope
        let carrierID: String?
        let carrierTopic: String?
        let targetID: String
        let expectedRootID: String?
        var reviewedPinAt: String? = nil

        var isQuote: Bool { carrierID != nil }
        var title: String { isQuote ? "Quoted message" : reviewedPinAt == nil ? "Search result" : "Pinned message" }

        func acceptsRoot(_ root: String?) -> Bool {
            isQuote && expectedRootID == nil || expectedRootID == root
        }
    }

    private struct MirrorQuoteJump: Equatable {
        let id = UUID()
        let messageId: String
    }
    @State private var composerFocused = false
    // R102 - the attachments tray (web chat-room.tsx 5113-5256 + trayGroups
    // 2581-2830): panel state, armed effect/incognito, the voice recorder,
    // the document picker and the photo picker - every tile wires a REAL
    // send, zero dead tiles.
    @State private var trayOpen = false
    @State private var roomCanvasSize = CGSize.zero
    @State private var trayEffectsOpen = false
    @State private var trayCommandsOpen = false
    @State private var armedEffect: String?
    @State private var anonNext = false
    @State private var docPickerOpen = false
    @State private var fileReview: (kind: ReviewedRoomMediaKind, scope: ReviewedRoomMediaScope)?
    @State private var photoReview: ReviewedRoomMediaScope?
    @State private var cameraReview: ReviewedRoomMediaScope?
    @State private var cameraBytes: Data?
    @State private var cameraRequestID = UUID()
    @State private var cameraOpen = false
    @State private var localAttachment: PulseStore.StagedAttachmentRow?
    @State private var localAttachmentScope: ReviewedRoomMediaScope?
    @State private var voiceRoomScope: ReviewedRoomMediaScope?
    @State private var localAttachmentCaption = ""
    @State private var photoPickerOpen = false
    @State private var photoItem: PhotosPickerItem?
    @State private var recording = false
    @State private var voiceRecorder: VoiceRecorder?
    // R42 - the durable recording journal row id for the current take.
    @State private var voiceJournalId: String?
    @State private var voiceJournalStore: PulseStore?
    @State private var recordingStartedAt: Date?
    @State private var recordSeconds = 0
    @State private var recordTimer: Timer?

    private var bubbleMax: CGFloat { UIScreen.main.bounds.width * 0.78 }
    private var headerPeer:WireConversationMember?{
        guard !row.isGroup,let viewer=session.viewer?.id else{return nil}
        return memberRows.first{$0.id != viewer}
    }

    private var roomHeader: some View {
        VStack(spacing: 0) {
            MirrorChatHeaderLayout(minimumIdentityWidth: roomTextSize >= .xxxLarge ? 220 : 152) {
                Button(action: onBack) {
                    Image(systemName: "chevron.left").font(.system(size: 20))
                        .foregroundColor(roomHighContrast ? .white : MirrorArt.textSoft)
                        .frame(width: 44, height: 44).contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Back to chats")
                Button {
                    menuOpen = false
                    activeSheet = .info
                } label: {
                    HStack(spacing: 8) {
                        if let peer=headerPeer {
                            RowAvatar(name:peer.name,colorName:peer.color,photoPath:peer.avatar,size:40,personID:peer.id).accessibilityHidden(true)
                        }else{
                            MirrorAvatarTile(name:row.title,color:row.color,isGroup:row.isGroup,id:row.id,online:false,
                                showPresence:false,size:40,corner:20,groupPhoto: row.groupPhoto,
                                avatarPath: row.avatarPath, avatarSubject: row.avatarSubject).accessibilityHidden(true)
                        }
                        VStack(alignment:.leading,spacing:1){
                            Text(headerPeer.map{PulseDMIdentity.firstName($0.name,fallback:row.title)} ?? row.title)
                                .font(.headline).foregroundColor(roomHighContrast ? .white : MirrorArt.text)
                                .lineLimit(2).fixedSize(horizontal: false, vertical: true)
                            if session.connected && scenePhase == .active,
                               let typer=session.typers(in:row.id,excluding:session.viewer?.id).first {
                                HStack(spacing:4) {
                                    TypingDotsView().accessibilityHidden(true)
                                    Text(typer.userName+" is typing").font(.caption2)
                                        .foregroundColor(roomHighContrast ? .white : MirrorArt.accent2).lineLimit(2)
                                }
                            } else if row.isGroup {
                                Text(row.subtitle).font(.caption2)
                                    .foregroundColor(roomHighContrast ? .white.opacity(0.88) : MirrorArt.dim).lineLimit(2)
                            } else if let peer=headerPeer {
                                RoomPeerPresenceLabel(session:session,room:row.id,peer:peer.id,maximumLines:2)
                            }
                        }
                    }
                    .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                    .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
                .accessibilityHint("Opens chat info")
                HStack(spacing: 2) {
                    // R106 - the header dials are LIVE (web parity: DMs dial
                    // the 1:1 engine, groups dial the mesh engine; the engines
                    // own every gate - idle checks, exclusion, offline,
                    // permissions - and the call overlays render ABOVE the
                    // preview per the R105 mount contract).
                    Button {
                        dialRoom(kind: .video)
                    } label: {
                        Image(systemName: "video").font(.system(size: 18)).foregroundColor(roomHighContrast ? .white : MirrorArt.textSoft).frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel(row.isGroup ? "Start group video call in \(row.title)" : "Start video call")
                    Button {
                        dialRoom(kind: .voice)
                    } label: {
                        Image(systemName: "phone").font(.system(size: 18)).foregroundColor(roomHighContrast ? .white : MirrorArt.textSoft).frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel(row.isGroup ? "Start group voice call in \(row.title)" : "Start voice call")
                    Button {
                        menuOpen = true
                    } label: {
                        Image(systemName: "ellipsis").font(.system(size: 18)).foregroundColor(roomHighContrast ? .white : MirrorArt.textSoft)
                            .frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Chat options")
                }
            }
            .padding(.horizontal, 6)
            Rectangle().fill(roomHighContrast ? Color.white.opacity(0.58) : MirrorArt.hairline)
                .frame(height: 1).accessibilityHidden(true)
        }
        .background(roomHighContrast ? MirrorArt.bg : MirrorArt.bg.opacity(0.7))
    }

    var body: some View {
        roomContent
            .disabled(dmRetired)
            .opacity(dmRetired ? 0 : 1)
            .accessibilityHidden(dmRetired)
            .onReceive(session.retiredDmEvents) { room in
                if room == row.id { closeRetiredDm(announce: true) }
            }
            .task(id: "retirement:\(session.sessionGeneration):\(session.api.baseURL):\(session.ready):\(session.connected):\(session.isForeground):\(scenePhase)") {
                guard row.isDirectChat, scenePhase == .active, !dmRetired else { return }
                if await session.watchDmRetirement(row.id), !Task.isCancelled { closeRetiredDm() }
            }
    }

    private var roomStack: some View {
        VStack(spacing: 0) {
            if let staged=localAttachment, localAttachmentScope?.currentStore(session) != nil {
                localAttachmentReview(staged)
            }
            roomHeader
            mirrorMaskRecovery
            if row.isGroup {
                TopicBar(topics: mirrorTopics, activeTopicId: selectedTopicId,
                    onSelect: selectMirrorTopic, onCreate: { _, _ in }, onRetire: retireMirrorTopic,
                    onReviewedCreate: createMirrorTopic)
            }
            if let loadError {
                roomReloadNotice(loadError)
            }
            if roomOperations.pending.contains("game-create") {
                ProgressView("Confirming challenge…").font(.caption)
            }
            roomTimeline
            if let treatmentIssue, !recording {
                PulseRecoveryNotice(message: treatmentIssue, actionLabel: "Check saved choice", pinnedDark: true,
                    onAction: { checkMirrorTreatment(reclaim: true) })
                    .padding(.horizontal, 12).padding(.bottom, 6)
            }
            if treatmentReady, treatmentNeedsReview, let name = armedEffect.flatMap(ArmedInteraction.init(rawValue:)) {
                VStack(alignment: .leading, spacing: 6) {
                    Text(draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
                        ? "\(name.title) was saved for the next message."
                        : "Your draft was prepared as \(name.title).")
                        .font(.subheadline.weight(.semibold))
                    ViewThatFits(in: .horizontal) {
                        HStack(spacing: 12) { mirrorTreatmentReviewActions(name) }
                        VStack(alignment: .leading, spacing: 2) { mirrorTreatmentReviewActions(name) }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(.horizontal, 12).padding(.vertical, 8)
                .foregroundStyle(MirrorArt.text)
                .background(MirrorArt.glass7, in: RoundedRectangle(cornerRadius: 12))
                .padding(.horizontal, 12).padding(.bottom, 6)
            }
            // The chosen treatment is separate from opening the tray and sending.
            if (armedEffect != nil && !treatmentNeedsReview) || anonNext {
                HStack(spacing: 6) {
                    if let effect = armedEffect, !treatmentNeedsReview {
                        armedPill(
                            icon: "sparkles",
                            label: (ArmedInteraction(rawValue: effect)?.title ?? effect.capitalized) + " · next message",
                            tint: Color(red: 0xC4/255.0, green: 0xB5/255.0, blue: 0xFD/255.0),
                            wash: Color(red: 0x8B/255.0, green: 0x5C/255.0, blue: 0xF6/255.0)
                        ) {
                            if ArmedInteraction(rawValue: effect) != nil { reviewPlainMirrorDraft() }
                            else { armedEffect = nil }
                        }
                    }
                    if anonNext {
                        armedPill(
                            icon: "theatermasks",
                            label: "anon armed - next send hides your name",
                            tint: MirrorArt.accent2,
                            wash: MirrorArt.accent
                        ) { anonNext = false }
                    }
                    Spacer(minLength: 0)
                }
                .padding(.horizontal, 12).padding(.bottom, 6)
            }

            mirrorTryDraft
            mirrorSoundPreview
            if let review = replyReview, !recording { mirrorReplyBanner(review) }

            // R102 - the attachments tray (web 5140-5213): an inline block
            // that opens DIRECTLY ABOVE the composer. SwiftUI's keyboard
            // avoidance lifts the whole column, so the panel rides above the
            // IME - the paperclip answers while the keyboard is up, the exact
            // complaint the Android R101 round fixed on the Kotlin side.
            if trayOpen && !recording {
                trayPanel
                    .transition(.move(edge: .bottom).combined(with: .opacity))
            }

            mirrorComposer
        }
    }

    private var roomTimeline: some View {
        GeometryReader { viewport in
            mirrorTimelineScroll(height: viewport.size.height)
        }
    }

    private func mirrorTimelineScroll(height: CGFloat) -> some View {
        let proofWindow = visibleMaskWindow
        return ScrollViewReader { proxy in
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 0) {
                    olderHistoryControl
                    if historySeeded && selectedTopicId != nil && topicMessages.isEmpty && loadError == nil {
                        Text("No messages in this topic yet.").font(.caption).foregroundStyle(MirrorArt.textSoft)
                            .frame(maxWidth: .infinity).padding(.vertical, 22)
                    }
                    ForEach(MirrorCluster.entries(topicMessages), id: \.id) { entry in
                        switch entry {
                        case .day(_, let label):
                            Text(label)
                                .font(.system(size: 11, weight: .medium)).foregroundColor(MirrorArt.faint)
                                .frame(maxWidth: .infinity).padding(.vertical, 12)
                        case .stamp(_, let iso):
                            Text(MirrorISO.hhmm.string(from: MirrorISO.parse(iso) ?? Date()))
                                .font(.system(size: 11, weight: .medium)).foregroundColor(MirrorArt.faint)
                                .frame(maxWidth: .infinity).padding(.vertical, 4)
                        case .message(_, let message, let head):
                            mirrorTimelineBubble(message, head: head, proofWindow: proofWindow)
                        }
                    }
                    Color.clear.frame(height: 1).id("read-tail")
                        .background(GeometryReader { geometry in
                            Color.clear.preference(key: PulseRoomViewportKey.self,
                                value: PulseRoomViewport(tail: geometry.frame(in: .named("mirror-read-viewport"))))
                        })
                }
                .padding(.horizontal, 12).padding(.top, 12).padding(.bottom, 8)
            }
            .background {
                if let settings=session.prefs {
                    PersonalRoomWallpaper(room:row.id,visit:readVisitID,session:session,prefs:settings,
                        dark:true,underChatChrome:true,
                        look:roomThemeVisible ? roomThemeReview?.lookInRoom(row.id,readVisitID,session:session) : nil)
                }
            }
            .coordinateSpace(name: "mirror-read-viewport")
            .onPreferenceChange(PulseRoomViewportKey.self) { layout in
                visibleReadIDs = PulseReadViewport.visibleIDs(layout.messages, height: height)
                isReadingTail = PulseReadViewport.tailVisible(layout.tail, height: height)
                updateReadBoundary()
            }
            .onDisappear { visibleReadIDs = []; updateReadBoundary() }
            .onChange(of: topicMessages.last?.id) { _ in
                if quoteDestination == nil, threadPresentation == nil,
                   (!didInitialScroll || isReadingTail || topicMessages.last?.senderId == session.viewer?.id) {
                    if !topicMessages.isEmpty { proxy.scrollTo("read-tail", anchor: .bottom); didInitialScroll = true }
                }
                updateReadBoundary()
            }
            .onChange(of: historyScrollAnchor) { _, anchor in
                guard let anchor, topicMessages.contains(where: { $0.id == anchor.messageId }) else { return }
                proxy.scrollTo(anchor.messageId, anchor: .top)
            }
            .onChange(of: quoteJump) { _, jump in
                guard let jump, topicMessages.contains(where: { $0.id == jump.messageId }) else { return }
                withAnimation(.pulse(.pulseSoft, reduceMotion: reduceMotion)) { proxy.scrollTo(jump.messageId, anchor: .center) }
            }
            .task(id: quoteJump?.id) {
                guard let jump = quoteJump else { return }
                do { try await Task.sleep(nanoseconds: 1_650_000_000) } catch { return }
                if quoteJump == jump { quoteJump = nil }
            }
            .onChange(of: trayOpen) { _ in updateReadBoundary() }
            .onChange(of: activeSheet != nil || menuOpen || trayEffectsOpen || docPickerOpen || photoPickerOpen ||
                      quoteDestination != nil || threadPresentation != nil ||
                      roomThemeReview != nil || pendingRoomTheme != nil) { _ in updateReadBoundary() }
            // R102 tap-away scrim (web 5113-5131): a transparent catcher
            // over the message list closes the tray; the tray + composer
            // themselves stay interactive.
            .overlay {
                if trayOpen {
                    Color.clear
                        .contentShape(Rectangle())
                        .onTapGesture { withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { trayOpen = false } }
                }
            }
        }

    }

    private func mirrorTimelineBubble(_ message: WireChatMessage, head: Bool, proofWindow: MirrorMaskWindow?) -> some View {
        let reply: (() -> Void)? = canQuoteInMirror(message) ? { chooseMirrorReply(message) } : nil
        let thread: (() -> Void)? = canOpenMirrorThread(message) ? { openMirrorThread(message) } : nil
        let mayDelete = message.senderId == session.viewer?.id && message.deletedAt == nil &&
            !message.id.hasPrefix("local_") && !roomOperations.pending.contains("delete-own")
        let delete: (() -> Void)? = mayDelete ? { deleteOwnTarget = message.id } : nil
        let delivered = message.allowsOrdinaryRoomMotion ? deliveryMotion.cue(for: message.id, scope: motionScope) : nil
        return MirrorBubble(
            privateConversationID: row.isDirectChat ? row.id : nil,
            message: message,
            mine: message.senderId == session.viewer?.id,
            isGroup: row.isGroup,
            head: head,
            memberNames: memberNames,
            maskAuthorName: maskReference(message).flatMap { visibleMaskProofs.name($0, in: proofWindow) },
            maskQuoteName: quoteMaskReference(message).flatMap { visibleMaskProofs.name($0, in: proofWindow) },
            receiptMembers: receiptVisibility && session.mayShareOutgoingReadReceipt ? memberRows : [],
            viewerId: session.viewer?.id ?? "",
            bubbleMax: bubbleMax,
            mediaBaseURL: session.api.baseURL,
            api: session.api,
            onToast: { session.toasts.show($0) },
            onToggleReaction: { emoji in react(message.id, emoji) },
            openViewOnce: { openOneTimePhoto(message) },
            openOrdinaryPhoto: {
                guard scenePhase == .active, session.isForeground, oneTimeTarget == nil,
                      message.conversationId == row.id, message.deletedAt == nil,
                      PulseRemediationLogic.isAlive(message.expiresAt) else { return }
                oneTimeMessageID = message.id
                oneTimeTarget = MediaLightboxTarget(url: nil, caption: message.content,
                    expiresAt: message.expiresAt, reviewedPhoto: message)
            },
            viewOnceBusy: oneTimeRequest != nil || oneTimeTarget != nil,
            onReply: reply,
            onOpenThread: thread,
            onOpenQuote: { openMirrorQuote($0, in: message) },
            hasThreadReplies: (signedThreadCounts[message.id] ?? threadReplyCounts[message.id] ?? 0) > 0,
            onRequestDelete: delete,
            gifSession: session,
            onPollUpdate: { revised in
                if session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) {
                    acceptCarrier(revised)
                }
            }
        )
        .modifier(RoomDeliveryInk(cue: delivered))
        .environment(\.roomConfirmationScope,motionScope)
        .environment(\.soundWordPlaybackScope, roomSoundWord)
        .environment(\.pulseThreadMagicReader, roomMagicReader)
        .environment(\.roomOwnDeleteCue,ownDeletion.cue)
        .padding(.top, head ? 10 : 2)
        .overlay {
            if quoteJump?.messageId == message.id {
                RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.accent2, lineWidth: 1)
                    .allowsHitTesting(false)
            }
        }
        .id(message.id)
        .background(GeometryReader { geometry in
            Color.clear.preference(key: PulseRoomViewportKey.self,
                value: PulseRoomViewport(messages: [message.id: geometry.frame(in: .named("mirror-read-viewport"))]))
        })
    }

    @ViewBuilder
    private var mirrorComposer: some View {
        // composer: art-input-pill + 44dp dark-glass FAB. Web 5658: the
        // plus rotates 45deg into an x while the tray is open and swaps
        // to the send plane the moment the draft or an armed effect exists.
        if recording {
            MirrorRecordingBar(
                seconds: recordSeconds,
                onCancel: { cancelVoiceRecording() },
                onSend: { finishAndSendVoice() }
            )
            .padding(.horizontal, 12).padding(.vertical, 12)
        } else {
            HStack(alignment: .bottom, spacing: 8) {
                let shape = RoundedRectangle(cornerRadius: 23, style: .continuous)
                let foreground = roomHighContrast ? Color.white : MirrorArt.text
                let secondary = roomHighContrast ? Color.white.opacity(0.88) : MirrorArt.dim
                MirrorComposerLayout(largeText: roomTextSize >= .xxxLarge) {
                    // paperclip: toggles the tray - the active state wears
                    // white/10 + the text tint (web paperclip language)
                    Button {
                        withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { trayOpen.toggle() }
                    } label: {
                        Image(systemName: "paperclip").font(.system(size: 17))
                            .foregroundColor(trayOpen ? foreground : secondary)
                            .frame(width: 44, height: 44)
                            .background(trayOpen ? Color.white.opacity(0.1) : Color.clear)
                            .clipShape(Circle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel(trayOpen ? "Close attachments" : "Open attachments")
                    PulseComposerInput(text: Binding(get: { draft }, set: { draft = $0 }),
                        focused: Binding(get: { composerFocused }, set: { composerFocused = $0 }),
                        placeholder: "Type here", session: session,
                        textColor: UIColor(foreground), placeholderColor: UIColor(secondary), font: .systemFont(ofSize: 15),
                        darkSurface: true)
                        .padding(.horizontal, 4).padding(.vertical, 6)
                    Button { requestMirrorCamera() } label: {
                        Image(systemName: "camera").font(.system(size: 17)).foregroundColor(secondary)
                            .frame(width: 44, height: 44)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Camera")
                }
                .padding(.horizontal, 4).padding(.vertical, 6)
                .frame(minHeight: 48)
                .background(roomHighContrast ? Color(red: 0.16, green: 0.12, blue: 0.10) : MirrorArt.glass7)
                // web focus hairline: ring-2 inset ring-accent/45 over the WHOLE pill
                .overlay(
                    shape.strokeBorder(MirrorArt.accent.opacity(roomHighContrast ? 0.9 : 0.45), lineWidth: 2)
                        .opacity(composerFocused ? 1 : 0).allowsHitTesting(false)
                )
                .overlay(shape.strokeBorder(roomHighContrast ? Color.white.opacity(0.58) : MirrorArt.hairline,
                                            lineWidth: 1).allowsHitTesting(false))
                .clipShape(shape)
                .disabled(maskReview != nil || maskDecision != nil)

                Button {
                    if hasSendPayload {
                        send()
                    } else {
                        withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) { trayOpen.toggle() }
                    }
                } label: {
                    Image(systemName: hasSendPayload ? "paperplane.fill" : "plus")
                        .font(.system(size: 18)).foregroundColor(MirrorArt.text)
                        .frame(width: 44, height: 44)
                        .background(MirrorArt.glass7)
                        .overlay(Circle().strokeBorder(MirrorArt.hairline, lineWidth: 1))
                        .clipShape(Circle())
                        .rotationEffect(.degrees(hasSendPayload ? 0 : (trayOpen ? 45 : 0)))
                }
                .buttonStyle(.plain)
                .disabled(maskReview != nil || maskDecision != nil || (hasSendPayload && maskHeldHere))
                .accessibilityLabel(hasSendPayload ? (treatmentNeedsReview ? "Review message treatment before sending" : "Send message")
                    : (trayOpen ? "Close more actions" : "More message actions"))
            }
            .padding(.horizontal, 12).padding(.vertical, 12)
        }
    }

    private var roomChrome: some View {
        roomStack
        .background {
            GeometryReader { canvas in
                Color.clear.preference(key: MirrorRoomCanvasSize.self, value: canvas.size)
            }.allowsHitTesting(false)
        }
        .onPreferenceChange(MirrorRoomCanvasSize.self) { size in
            if size != roomCanvasSize { roomCanvasSize = size }
        }
        .background(PulseReadPresentationAnchor(session: session, owner: readVisitID))
        .background(maskProofMonitor)
        .confirmationDialog("Send this draft as plain text?", isPresented: Binding(
            get: { plainTreatmentReview != nil }, set: { if !$0 { plainTreatmentReview = nil } }),
            titleVisibility: .visible, presenting: plainTreatmentReview) { reviewed in
            Button("Use plain text") {
                guard savedTreatment == reviewed.marker else {
                    plainTreatmentReview = nil
                    checkMirrorTreatment()
                    return
                }
                if replaceMirrorTreatment(nil) { armedEffect = nil }
                plainTreatmentReview = nil
            }
            Button("Keep treatment", role: .cancel) { plainTreatmentReview = nil }
        } message: { _ in
            Text("The effect will be removed. Your text will stay here until you send it yourself.")
        }
        .background {
            if let settings = session.prefs {
                PulseRoomPrivacyBinding(settings: settings, evidence: privacyEvidence, session: session, room: row.id)
            } else {
                PulseWindowPrivacyShield(policy: { true })
            }
        }
        .overlay(alignment: .topTrailing) {
            if menuOpen {
                MirrorRoomKebab(
                    isGroup: row.isGroup,
                    muted: row.muted,
                    onDismiss: { menuOpen = false },
                    onRoomInfo: { menuOpen = false; activeSheet = .info },
                    onRoomTheme: { beginRoomTheme() },
                    onMaskControls: row.isGroup && row.id.hasPrefix("g_") ? beginMirrorMaskControls : nil,
                    onSearch: beginMirrorRoomSearch,
                    onPinned: beginMirrorPins,
                    onMute: { preset in
                        menuOpen = false
                        setRoomMuted(until: preset)
                    }
                )
            }
        }
        .modifier(RoomThemeLookHost(review:$roomThemeReview,session:session,room:row.id,
            visit:readVisitID,dark:true,underChatChrome:true,visible:roomThemeVisible))
    }

    private var roomSheets: some View {
        roomChrome
        .fullScreenCover(item: $oneTimeTarget, onDismiss: { oneTimeMessageID = nil }) { target in
            MediaLightboxView(url: target.url, caption: target.caption, expiresAt: target.expiresAt, singleUse: target.singleUse,
                reviewedPhoto: target.reviewedPhoto, oncePhoto: target.oncePhoto, session: session)
        }
        .sheet(item: $threadPresentation) { target in
            if target.scope.currentStore(session) != nil {
                ThreadView(conversation: target.room, root: target.root, session: session, maskOwner: session,
                           namedActionState: { observed in mirrorThreadNamedState(target, session: observed) },
                           initialJumpMessageId: target.initialReply, readAuthority: target.authority)
                    .id(target.authority.id)
            }
        }
        .sheet(item: $quoteDestination) { review in
            TimelineView(.periodic(from: .now, by: 1)) { _ in
                mirrorQuotePreview(review)
            }
            .presentationDragIndicator(.visible)
        }
        .sheet(item: $activeSheet, onDismiss: finishMirrorRoomSheet) { sheet in
            let generation = session.sessionGeneration
            MirrorRoomSheetView(
                sheet: sheet,
                row: row,
                readVisit:readVisitID,
                session: session,
                messages: messages,
                memberRows: memberRows,
                draftText: draft,
                schedulingSupported: mirrorMayUsePlainDraft && !anonNext && selectedTopicId == nil,
                namedObjectsSupported: mirrorMayUsePlainDraft && !anonNext,
                richReview: richReview,
                locationReview: locationReview,
                searchScope: searchRoomScope,
                onSearchResult: selectMirrorSearchResult,
                pinnedScope: pinnedRoomScope,
                onOpenPin: selectMirrorPinnedMessage,
                canShareLocation: { activeSheet == .location && !anonNext && ChatLocationPrivacy.allowed },
                onInsertDraft: { text in
                    draft = text
                    composerFocused = true
                },
                onSent: {
                    if generation == session.sessionGeneration {
                        if sheet == .info { privacyEvidence.invalidate() }
                        refreshRevision &+= 1
                    }
                },
                onLeftGroup: {
                    if generation == session.sessionGeneration { activeSheet = nil; onBack() }
                },
                onOpenRoomTheme: queueRoomThemeFromInfo,
                captureScheduledDraft: { draftJournal?.captureReceipt() },
                onScheduled: { body, receipt in
                    if generation == session.sessionGeneration, mirrorMayUsePlainDraft,
                       currentMirrorDraftHasNoTreatment(),
                       let receipt, draftJournal?.matches(receipt) == true,
                       draft.trimmingCharacters(in: .whitespacesAndNewlines) == body { draft = "" }
                },
                onCreated: { message in
                    if generation == session.sessionGeneration { acceptCarrier(message) }
                },
                onSendReactionObject: { sendMirrorPaletteItem($0.rawValue, effect: PulseEmojiBurstStyle.wire) },
                onSendEmojiPop: { sendMirrorPaletteItem($0, effect: "emoji_pop") }
            )
            .id(generation)
        }
    }

    private var roomAttachments: some View {
        roomSheets
        // R102 - real tray surfaces: documents via the system picker, photos
        // via PhotosPicker, and the 1s recording ticker.
        .photosPicker(isPresented: $photoPickerOpen, selection: $photoItem, matching: .images)
        .fullScreenCover(isPresented: $cameraOpen, onDismiss: finishMirrorCamera) {
            CameraPicker(onCapture: { image in
                guard let review = cameraReview, review.currentStore(session) != nil else { return }
                cameraBytes = PulseMediaSupport.downscaledJPEGData(from: image, chat: review.quality)
                if cameraBytes == nil { session.toasts.show("Couldn’t prepare the camera photo.") }
            }, onCancel: { cameraReview = nil; cameraBytes = nil }).ignoresSafeArea()
        }
        .fileImporter(isPresented: $docPickerOpen, allowedContentTypes: fileReview?.kind.fileTypes ?? PulseMediaSupport.documentTypes,
                      allowsMultipleSelection: false) { result in
            let review = fileReview
            fileReview = nil
            guard let review, review.scope.currentStore(session) != nil else { return }
            guard case .success(let urls) = result, let url = urls.first else {
                if case .failure = result { session.toasts.show("The selected file couldn’t be opened.") }
                return
            }
            prepareMirrorAttachment(review.scope) {
                switch review.kind {
                case .document: return try await PreparedRoomMedia.document(url)
                case .gif: return try await PreparedRoomMedia.gif(url)
                case .audio: return try await PreparedRoomMedia.audio(url)
                default: throw CocoaError(.userCancelled)
                }
            }
        }
        .task(id: "attachment|\(row.id)|\(session.sessionGeneration)|\(session.ready)") { restoreMirrorAttachment() }
        .onChange(of: session.recordingRecoveryRevision) { _, _ in restoreMirrorAttachment() }
        .onChange(of: localAttachmentCaption) { _, value in
            guard let saved = localAttachment, let store = localAttachmentScope?.currentStore(session) else { return }
            let limited = PulseMediaSupport.limitedCaption(value)
            if limited != value { localAttachmentCaption = limited; return }
            try? store.editStagedAttachment(selectionId: saved.selectionId, caption: limited, viewOnce: saved.viewOnce)
        }
        .onChange(of: photoItem) { _, item in
            guard let item else { return }
            let review = photoReview
            photoReview = nil; photoItem = nil
            guard let review else { return }
            prepareMirrorAttachment(review) {
                let jpeg = try await PulsePickedChatPhoto.load(item, quality: review.quality)
                return PreparedRoomMedia.photo(jpeg)
            }
        }
    }

    private var roomEvents: some View {
        roomAttachments
        .onReceive(session.messageVisibilityClock) { now in
            if let nextThreadCountExpiry, nextThreadCountExpiry <= now,
               let store = threadCountScope?.currentStore(session),
               let fresh = try? store.threadReplyCountSnapshot(conversationId: row.id, now: now) {
                threadReplyCounts = fresh.counts; self.nextThreadCountExpiry = fresh.nextExpiry
            }
            if let id = oneTimeMessageID {
                let canonical = try? session.store?.message(id: id, now: now)
                if canonical == nil || canonical?.deletedAt != nil || canonical?.conversationId != row.id {
                    clearOneTimePresentation()
                }
            }
            let visible = messages.filter { PulseRemediationLogic.isAlive($0.expiresAt, now: now) }
            if visible.count != messages.count {
                messages = visible
                updateReadBoundary()
            }
        }
        .confirmationDialog("Delete this message for everyone?",isPresented:Binding(
            get:{deleteOwnTarget != nil},set:{if !$0{deleteOwnTarget=nil}}
        ),titleVisibility:.visible,presenting:deleteOwnTarget){id in
            Button("Delete for everyone",role:.destructive){
                deleteOwnTarget=nil
                deleteOwnMessage(id)
            }
            Button("Cancel",role:.cancel){deleteOwnTarget=nil}
        }
        .onChange(of:deletePresentationScope){_,_ in
            ownDeletion.invalidate();deleteOwnTarget=nil
            clearOneTimePresentation()
        }
        .onChange(of: session.sessionGeneration) { _, _ in
            maskReview = nil; maskDecision = nil
            replyReview = nil; threadPresentation = nil; quoteJump = nil
            cancelMirrorQuoteOpen()
            resetMirrorTopics()
            observeMirrorThreadCounts()
            if let voice = voiceRoomScope, voice.currentStore(session) == nil { cancelVoiceRecording() }
            cameraReview = nil; fileReview = nil; photoReview = nil; cameraBytes = nil
            reactionGalleryScope = nil; richReview = nil
            if activeSheet == .reactionObjects || activeSheet == .poll || activeSheet == .sticker { activeSheet = nil }
        }
        .onChange(of: session.api.baseURL) { _, _ in
            maskReview = nil; maskDecision = nil
            replyReview = nil; threadPresentation = nil; quoteJump = nil
            cancelMirrorQuoteOpen()
            resetMirrorTopics()
            observeMirrorThreadCounts()
            if let voice = voiceRoomScope, voice.currentStore(session) == nil { cancelVoiceRecording() }
            restoreMirrorAttachment()
            reactionGalleryScope = nil; richReview = nil
            if activeSheet == .reactionObjects || activeSheet == .poll || activeSheet == .sticker { activeSheet = nil }
        }
        .task(id: maskReview?.id) {
            if let request = maskReview { await reviewMirrorMask(request) }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { maskReview = nil; maskDecision = nil }
        }
        .onChange(of: session.isForeground) { _, active in
            if !active {
                maskReview = nil; maskDecision = nil
                plainTreatmentReview = nil
                if savedTreatment != nil { treatmentNeedsReview = true }
                clearOneTimePresentation(); cancelMirrorQuoteOpen()
                if activeSheet == .search || activeSheet == .pinned { activeSheet = nil }
            }
        }
        .onChange(of: session.activeRoomId) { _, room in
            // A full-screen lightbox may suspend the presenting room.
            // A different room or a pending request losing its room is stale.
            if room != row.id { maskReview = nil; maskDecision = nil }
            if room != row.id && (room != nil || oneTimeTarget == nil) { clearOneTimePresentation() }
        }
        .onDisappear{ownDeletion.invalidate()}
        .onChange(of:motionScope,initial:true){_,scope in deliveryMotion.observe(motionRows,scope:scope)}
        .onChange(of:motionRows){_,rows in deliveryMotion.observe(rows,scope:motionScope)}
    }

    private var roomSignals: some View {
        roomEvents
        .onReceive(session.outboxEvents) { event in
            switch event {
            case .delivered(let message, let conversationId, let clientId):
                guard conversationId==row.id,message.conversationId==row.id,message.senderId==session.viewer?.id else{return}
                let tempId=PulseOutboxEngine.tempMessageId(clientId:clientId)
                if message.allowsOrdinaryRoomMotion,
                   let original=messages.first(where:{$0.id==tempId && $0.senderId==message.senderId}),
                   let at=PulseFormat.date(original.createdAt){
                    deliveryMotion.acknowledge(RoomMotionAck(id:message.id,localAt:at),scope:motionScope)
                }
                roomOperations.invalidateReads()
                messages.removeAll { $0.id == tempId }
                acceptCarrier(message)
            case .dropped(let clientId, let conversationId):
                guard conversationId == row.id else { return }
                roomOperations.invalidateReads()
                messages.removeAll { $0.id == PulseOutboxEngine.tempMessageId(clientId: clientId) }
            }
        }
        .onReceive(session.signals) { signal in
            switch signal {
            case .messageNew(let id, let raw):
                guard id == row.id else { return }
                if let message = PulseSession.decodeMessage(from: raw) { acceptCarrier(message) }
                else { refreshRevision &+= 1 }
                readRevision &+= 1
            case .conversationUpdated(let id, _):
                guard id == row.id else { return }
                privacyEvidence.invalidate()
                receiptMembersRefresh.cancel()
                scheduleReadMembersRefresh()
            case .messageRead(let id, let reader, _, let ids, _, let all):
                if id == row.id {
                    scheduleReadMembersRefresh()
                    if all { roomOperations.invalidateReads() }
                    for messageId in ids {
                        if let message = try? session.store?.message(id: messageId) { acceptCarrier(message) }
                    }
                }
                if id == row.id && (all || reader != session.viewer?.id) { refreshRevision &+= 1 }
            case .messageDeleted(let id, let raw):
                guard id == row.id else { return }
                if let message = PulseSession.decodeMessage(from: raw) { acceptCarrier(message.deletedCopy()) }
                else { refreshRevision &+= 1 }
            case .messageReact(let id, let raw), .messageEnvelope(_, let id, let raw):
                guard id == row.id else { return }
                if let message = PulseSession.decodeMessage(from: raw) { acceptCarrier(message) }
                else { refreshRevision &+= 1 }
            default: break
            }
        }
    }

    private var roomContent: some View {
        roomSignals
        .onChange(of: session.connected) { connected in if connected { refreshRevision &+= 1 } }
        .onAppear {
            session.showRoomReadVisit(conversationId: row.id, entryID: readVisitID)
            observeMirrorThreadCounts()
            restoreMirrorAttachment()
            if !cameraOpen && cameraBytes != nil { finishMirrorCamera() }
            scheduleReadMembersRefresh()
            restoreMirrorDraftJournal()
            checkMirrorTreatment()
            updateReadBoundary()
        }
        .task(id: "composer-treatment|\(session.sessionGeneration)|\(session.api.baseURL)|\(session.ready)|\(scenePhase)|\(session.isForeground)") {
            guard scenePhase == .active, session.isForeground,
                  session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
            restoreMirrorDraftJournal()
            checkMirrorTreatment()
        }
        .onDisappear {
            maskReview = nil; maskDecision = nil
            plainTreatmentReview = nil
            if savedTreatment != nil { treatmentNeedsReview = true }
            // A presented full-screen cover owns the bytes and is dismissed by
            // its own foreground/expiry fences. Cancel any unresolved request.
            if oneTimeTarget == nil { clearOneTimePresentation() }
            cancelVoiceRecording()
            roomOperations.stop()
            threadReplyObserver?.cancel(); threadReplyObserver = nil; threadCountScope = nil
            topicOperations.stop(); topicReadTicket = UUID()
            cancelMirrorOlderHistory()
            cancelMirrorQuoteOpen(closePreview: false)
            receiptMembersRefresh.cancel()
            session.hideRoomReadVisit(conversationId: row.id, entryID: readVisitID)
        }
        .task(id: "threadCounts|\(session.sessionGeneration)|\(scenePhase)|\(session.realtimeRefreshTick)|\(PulseThreadCountPolling.recentRoots(topicMessages, visible: visibleReadIDs).joined(separator: ","))") {
            let watch = UUID()
            countWatch = watch; signedThreadCounts = [:]
            defer { if countWatch == watch { signedThreadCounts = [:] } }
            guard scenePhase == .active else { return }
            let roots = PulseThreadCountPolling.recentRoots(topicMessages, visible: visibleReadIDs)
            await PulseThreadCountPolling.run(room: row.id, roots: roots, session: session,
                current: { countWatch == watch && session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) },
                publish: { signedThreadCounts = $0 })
        }
        .task(id: "window-privacy:\(row.id):\(session.sessionGeneration):\(scenePhase):\(session.isForeground)") {
            guard scenePhase == .active, session.isForeground else { return }
            while !Task.isCancelled {
                privacyEvidence.expireIfNeeded()
                scheduleReadMembersRefresh()
                do { try await Task.sleep(nanoseconds: 15_000_000_000) } catch { return }
            }
        }
        .task(id: "members:\(session.readStateRevision(row.id)):\(scenePhase):\(session.isForeground):\(session.ready)") {
            if scenePhase == .active && session.isForeground { scheduleReadMembersRefresh() }
            else { receiptMembersRefresh.cancel() }
        }
        .task(id: "topics|\(topicRailRevision)|\(topicOperations.settledRevision)|\(session.sessionGeneration)|\(scenePhase)|\(session.connected)") {
            guard row.isGroup, scenePhase == .active else { return }
            while !Task.isCancelled {
                await refreshMirrorTopics()
                do { try await Task.sleep(nanoseconds: 20_000_000_000) } catch { return }
            }
        }
        .task(id: readRevision) {
            if readRevision > 0 && !Task.isCancelled && scenePhase == .active &&
                roomThemeReview == nil && pendingRoomTheme == nil {
                await session.markReadIfVisible(conversationId: row.id)
            }
        }
        .task(id: roomOperations.settledRevision) {
            if roomOperations.settledRevision > 0 && scenePhase == .active { await load() }
        }
        .task(id: "\(refreshRevision):\(scenePhase)") {
            guard scenePhase == .active else {
                cancelVoiceRecording()
                roomOperations.stop()
                cancelMirrorOlderHistory()
                return
            }
            if messages.isEmpty, let store = session.store {
                do {
                    messages = PulseTextDelivery.timeline(try store.messages(conversationId: row.id),
                        pending: try PulseTextDelivery.pendingMessages(store: store, conversationId: row.id))
                } catch { loadError = "Local messages could not be read." }
            }
            if await load(), !Task.isCancelled {
                await session.markReadIfVisible(conversationId: row.id)
            }
        }
    }

    private func setRoomMuted(until: String?) {
        let client = session.api, epoch = session.sessionGeneration, room = row.id, store = session.store
        guard session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
        let task = roomOperations.run(key: "mute", operation: {
            defer { if session.ownsSignedRoomRead(client, generation: epoch, store: store) { session.noteInboxChanged() } }
            do {
                let receipt = try await client.setMuted(conversationId: room, until: until)
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return false }
                if let date = receipt.date { session.toasts.show("Muted until \(PulseFormat.listStamp(date))") }
                else { session.toasts.show("Notifications unmuted") }
                return true
            } catch {
                guard !Task.isCancelled, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return false }
                session.toasts.show("Couldn't confirm the mute. Refresh this chat before retrying.")
                return false
            }
        })
        if task == nil { session.toasts.show("This chat is still updating. Please wait.") }
    }

    private func updateReadBoundary() {
        guard session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
        let ids = !dmRetired && !trayOpen && activeSheet == nil && !menuOpen && !trayEffectsOpen && !docPickerOpen && !photoPickerOpen &&
            threadPresentation == nil && quoteDestination == nil && roomThemeReview == nil && pendingRoomTheme == nil
            ? topicMessages.filter {
            visibleReadIDs.contains($0.id) && !$0.id.hasPrefix("local_") && $0.deletedAt == nil &&
                PulseRemediationLogic.isAlive($0.expiresAt)
        }.map(\.id) : []
        session.setVisibleReadBoundaries(conversationId: row.id, messageIds: ids)
    }

    private func closeRetiredDm(announce: Bool = false) {
        guard row.isDirectChat, !dmRetired else { return }
        dmRetired = true
        roomThemeReview = nil; pendingRoomTheme = nil
        if announce, scenePhase == .active, session.isForeground,
           session.recognizesRoomMediaVisit(conversationId: row.id, entryID: readVisitID) {
            session.toasts.show("Chat deleted for both")
        }
        messages.removeAll()
        visibleReadIDs.removeAll()
        updateReadBoundary()
        roomOperations.stop()
        cancelMirrorOlderHistory()
        cancelMirrorQuoteOpen()
        clearOneTimePresentation()
        ownDeletion.invalidate()
        activeSheet = nil; threadPresentation = nil; quoteDestination = nil; pendingRoomFocus = nil
        cameraOpen = false; docPickerOpen = false; photoPickerOpen = false
        replyReview = nil; draftJournal = nil; draftText = ""
        savedTreatment = nil; armedEffect = nil; plainTreatmentReview = nil; treatmentReady = false
        onBack()
    }

    private func clearOneTimePresentation() {
        oneTimeRequest = nil
        oneTimeTask?.cancel()
        oneTimeTask = nil
        oneTimeMessageID = nil
        oneTimeTarget = nil
    }

    private func openOneTimePhoto(_ message: WireChatMessage) {
        guard oneTimeRequest == nil, oneTimeTarget == nil, scenePhase == .active,
              session.isForeground, !UIScreen.main.isCaptured, session.ready,
              session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID),
              let viewer = session.viewer?.id, message.conversationId == row.id, message.parentId == nil,
              PulseViewOnceAccess.canRequest(message, viewerId: viewer),
              message.imagePath == "/api/messages/\(message.id)/view-once" else { return }
        let epoch = session.sessionGeneration, base = session.api.baseURL, openID = UUID()
        oneTimeRequest = openID
        oneTimeTask = Task {
            defer {
                if oneTimeRequest == openID { oneTimeTask = nil; oneTimeRequest = nil }
            }
            guard !Task.isCancelled, oneTimeRequest == openID, scenePhase == .active,
                  session.isForeground, !UIScreen.main.isCaptured, session.sessionGeneration == epoch,
                  session.api.baseURL == base, session.viewer?.id == viewer,
                  session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
            let granted = await session.consumeViewOnce(message) {
                oneTimeRequest == openID && scenePhase == .active &&
                    session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID)
            }
            guard !Task.isCancelled, oneTimeRequest == openID, session.sessionGeneration == epoch,
                  session.api.baseURL == base, session.viewer?.id == viewer,
                  session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
            // Adopt ONLY the stored burn marker, never the ephemeral open URL.
            if let retained = try? session.store?.message(id: message.id), retained.viewedAt != nil,
               retained.imagePath == message.imagePath {
                acceptCarrier(retained)
            }
            guard scenePhase == .active, session.isForeground, !UIScreen.main.isCaptured,
                  let granted, granted.owns(session) else { return }
            oneTimeMessageID = message.id
            oneTimeTarget = MediaLightboxTarget(url: nil, caption: "One-time photo", expiresAt: granted.message.expiresAt,
                                               singleUse: true, oncePhoto: granted)
        }
    }

    private func deleteOwnMessage(_ id:String){
        guard scenePhase == .active,session.isForeground,
              session.ownsRoomReadVisit(conversationId:row.id,entryID:readVisitID),
              !roomOperations.pending.contains("delete-own"),
              let original=messages.first(where:{$0.id==id && $0.conversationId==row.id}),
              original.senderId==session.viewer?.id,original.deletedAt==nil else{return}
        let epoch=session.sessionGeneration
        let present=ownDeletion.begin(id:id,foreground:true)
        roomOperations.run(key:"delete-own",operation:{
            do{
                var fresh=false
                let tombstone=try await session.mutateMessage(original,action:.delete,onFreshDeletion:{fresh=true})
                guard !Task.isCancelled,session.sessionGeneration==epoch else{return false}
                acceptCarrier(tombstone)
                if fresh,scenePhase == .active,session.isForeground,
                   session.ownsRoomReadVisit(conversationId:row.id,entryID:readVisitID){present()}
                return true
            }catch is CancellationError{return false}
            catch{
                if session.sessionGeneration==epoch{session.toasts.show("Deletion wasn’t confirmed.")}
                return false
            }
        })
    }

    private func acceptCarrier(_ message: WireChatMessage) {
        guard !dmRetired, message.conversationId == row.id, let store = session.store,
              (try? store.isDmRetired(row.id)) == false else { return }
        roomOperations.invalidateReads()
        let committed = (try? store.mergeMessages([message]))?.first ?? message
        let next = PulseTextDelivery.timeline(messages, pending: [committed])
        let local = PulseQuotePrivacy.project(next, known: [committed])
        messages = (try? store.projectCachedQuotes(local)) ?? local
    }

    private func observeMirrorThreadCounts() {
        threadReplyObserver?.cancel()
        threadReplyObserver = nil; threadCountScope = nil; threadReplyCounts = [:]; nextThreadCountExpiry = nil
        guard let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, requireVisible: false),
              let store = scope.currentStore(session) else { return }
        threadCountScope = scope
        threadReplyObserver = store.observeThreadReplyCounts(conversationId: row.id)
            .receive(on: DispatchQueue.main)
            .removeDuplicates()
            .sink(receiveCompletion: { _ in }, receiveValue: { snapshot in
                guard threadCountScope?.id == scope.id, scope.currentStore(session) === store else { return }
                let fresh = snapshot.nextExpiry.map { $0 <= Date() } == true ?
                    (try? store.threadReplyCountSnapshot(conversationId: row.id)) : snapshot
                if let fresh { threadReplyCounts = fresh.counts; nextThreadCountExpiry = fresh.nextExpiry }
            })
    }

    private func mirrorRootIsLive(_ message: WireChatMessage) -> Bool {
        message.conversationId == row.id && message.parentId == nil && !message.id.hasPrefix("local_") &&
            message.deletedAt == nil && message.mask == nil && message.anon != true && PulseRemediationLogic.isAlive(message.expiresAt)
    }

    private func mirrorSource(_ id: String, scope: ReviewedRoomMediaScope) -> WireChatMessage? {
        guard let store = scope.currentStore(session),
              let message = try? store.message(id: id), mirrorRootIsLive(message) else { return nil }
        return message
    }

    private func mirrorSummary(_ scope: ReviewedRoomMediaScope) -> WireConversationSummary? {
        guard let store = scope.currentStore(session), let row = try? store.cachedConversation(id: scope.room),
              let json = row.wireJson, let summary = try? JSONDecoder().decode(WireConversationSummary.self, from: Data(json.utf8)),
              summary.id == scope.room else { return nil }
        return summary
    }

    private func canQuoteInMirror(_ message: WireChatMessage) -> Bool {
        !anonNext && !recording && mirrorRootIsLive(message)
    }

    private func chooseMirrorReply(_ requested: WireChatMessage) {
        guard canQuoteInMirror(requested),
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID,
                                                topic: requested.topicId, reply: requested.id),
              mirrorSource(requested.id, scope: scope)?.topicId == requested.topicId else {
            session.toasts.show("This message isn’t available to reply to.")
            return
        }
        replyReview = scope
        trayOpen = false; trayEffectsOpen = false; trayCommandsOpen = false
        composerFocused = true
    }

    private func mirrorReplyBanner(_ review: ReviewedRoomMediaScope) -> some View {
        TimelineView(.periodic(from: .now, by: 1)) { _ in
            mirrorReplyContent(review)
        }
    }

    private func mirrorReplyContent(_ review: ReviewedRoomMediaScope) -> some View {
        let source = review.reply.flatMap { mirrorSource($0, scope: review) }
        let content = source?.viewOnce == true ? "View-once message" :
            (source?.interactionPreview ?? source?.content ?? "Remove this reply to send a new message.")
        return HStack(spacing: 8) {
            Image(systemName: "arrowshape.turn.up.left.fill").foregroundStyle(MirrorArt.accent2)
                .accessibilityHidden(true)
            VStack(alignment: .leading, spacing: 2) {
                Text(source.map { "Replying to " + $0.displayAuthorName } ?? "Quoted message unavailable")
                    .font(.caption.weight(.semibold)).lineLimit(1)
                Text(content.isEmpty ? "Attachment" : String(content.prefix(120)))
                    .font(.caption).foregroundStyle(MirrorArt.textSoft).lineLimit(1)
            }
            Spacer(minLength: 0)
            Button { replyReview = nil } label: {
                Image(systemName: "xmark").frame(width: 44, height: 44)
            }.buttonStyle(.plain).accessibilityLabel("Remove reply")
        }.padding(.horizontal, 12).modifier(PulseBotanicalPanelChrome()).padding(.horizontal, 12)
    }

    private func mirrorThreadNamedState(_ target: MirrorThreadDestination, session observed: PulseSession) -> ThreadNamedActionState {
        let scope = target.scope, room = row.id
        guard observed === session, threadPresentation?.id == target.id,
              scope.room == room, scope.visit == readVisitID, target.room.id == room, target.room.isGroup == row.isGroup,
              target.root.conversationId == room, observed.activeRoomId == room,
              observed.isForeground, scenePhase == .active, !dmRetired, !recording,
              activeSheet == nil, !cameraOpen, !docPickerOpen, !photoPickerOpen,
              cameraReview == nil, fileReview == nil, photoReview == nil, deleteOwnTarget == nil,
              quoteDestination == nil, quoteOpenRequest == nil, roomThemeReview == nil, pendingRoomTheme == nil,
              oneTimeTarget == nil, oneTimeRequest == nil,
              let store = scope.currentStore(observed, requireVisible: true), store.composerOwner == scope.signed.owner,
              observed.ownsSignedRoomRead(observed.api, generation: scope.signed.epoch, store: store),
              !observed.threadAccessDenied(rootId: target.root.id) else { return .unavailable }
        // Both Mask transactions only apply to native g_ rooms; a signed
        // legacy group has no durable Mask and keeps normal named replies.
        guard room.hasPrefix("g_") else { return .ready }
        guard row.isGroup else { return .unavailable }
        guard maskReview == nil, maskDecision == nil else { return .maskNeedsReview }
        do {
            // The Mirror composer already owns these exact durable holds. Do
            // not create a parallel RoomViewModel or trust a cached open flag.
            if try store.hasPendingMaskStart(room: room) { return .maskNeedsReview }
            if try store.hasKnownOwnMaskHold(owner: scope.signed.owner, room: room) { return .maskActive }
            if try store.hasPendingMaskStart(room: room) || maskHeldHere { return .maskNeedsReview }
            // Enqueue/retry still checks pending and active atomically; this
            // is only the local presenter, not proof of remote Mask state.
            return .ready
        } catch { return .maskNeedsReview }
    }

    private func canOpenMirrorThread(_ message: WireChatMessage) -> Bool {
        mirrorRootIsLive(message) && !session.threadAccessDenied(rootId: message.id)
    }

    private func openMirrorThread(_ requested: WireChatMessage) {
        guard canOpenMirrorThread(requested), threadPresentation == nil, quoteDestination == nil,
              quoteOpenRequest == nil, !recording,
              !roomOperations.pending.contains("open-thread"),
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID),
              let root = mirrorSource(requested.id, scope: scope) else { return }
        if let summary = mirrorSummary(scope) {
            threadPresentation = MirrorThreadDestination(room: summary, root: root, scope: scope)
            return
        }
        let api = session.api
        roomOperations.run(key: "open-thread", operation: {
            do {
                let summary = try await api.conversationDetail(id: scope.room, userId: api.userId)
                guard !Task.isCancelled, summary.id == scope.room, scope.currentStore(session, requireVisible: true) != nil,
                      !session.threadAccessDenied(rootId: root.id), let stillLive = mirrorSource(root.id, scope: scope) else { return false }
                threadPresentation = MirrorThreadDestination(room: summary, root: stillLive, scope: scope)
                return true
            } catch {
                if !Task.isCancelled && scope.currentStore(session) != nil {
                    session.toasts.show("This thread couldn’t be opened.")
                }
                return false
            }
        })
    }

    private func cancelMirrorQuoteOpen(closePreview: Bool = true) {
        quoteOpenRequest = nil
        quoteOpenTask?.cancel()
        quoteOpenTask = nil
        if closePreview { quoteDestination = nil; pendingRoomFocus = nil }
    }

    // This flag is only an affordance. The durable store still checks both holds
    // in the enqueue transaction, including writes made by a different window.
    private func refreshMirrorMaskHold(_ store: PulseStore, owner: String) {
        guard row.isGroup, row.id.hasPrefix("g_") else { maskHeldHere = false; return }
        do {
            maskHeldHere = try store.hasKnownOwnMaskHold(owner: owner, room: row.id) ||
                store.hasPendingMaskStart(room: row.id)
        } catch { maskHeldHere = true }
    }

    @ViewBuilder private var mirrorMaskRecovery: some View {
        if let review = maskReview {
            HStack(spacing: 8) {
                ProgressView().accessibilityHidden(true)
                if case .check = review.action {
                    Text("Checking Mask status…")
                    Spacer()
                    Button("Cancel") { if maskReview?.id == review.id { maskReview = nil } }.frame(minHeight: 44)
                } else {
                    Text("Confirming Mask change…")
                    Spacer()
                }
            }.font(.caption).padding(.horizontal, 12)
        } else if let decision = maskDecision {
            VStack(alignment: .leading, spacing: 4) {
                switch decision.action {
                case .retry(let start):
                    Text("Your \(start.avatar) request is unconfirmed. Retrying may activate this mask. Your draft stays here and won’t send.")
                case .end(let mask):
                    Text("\(mask.alias) is active. Ending it keeps earlier messages masked. Your draft stays here for a separate Send under your name.")
                case .check: EmptyView()
                }
                HStack {
                    Button("Keep as is") {
                        if maskDecision?.id == decision.id { maskDecision = nil }
                    }.frame(minHeight: 44)
                    Spacer()
                    Button {
                        guard maskDecision?.id == decision.id else { return }
                        maskDecision = nil
                        maskReview = decision
                    } label: {
                        if case .retry = decision.action { Text("Retry same request") }
                        else { Text("End without revealing") }
                    }.frame(minHeight: 44)
                }
            }
            .font(.caption).padding(.horizontal, 12)
        } else if maskHeldHere {
            HStack(spacing: 8) {
                Text("Sending paused. Check your mask before sending by name.")
                Spacer()
                Button("Review mask", action: beginMirrorMaskControls).frame(minHeight: 44)
            }.font(.caption).padding(.horizontal, 12)
        }
    }

    private var mirrorMaskCanReview: Bool {
        !recording && voiceJournalId == nil && voiceRoomScope == nil &&
        !anonNext && activeSheet == nil && !trayOpen && !topicCreateInFlight && plainTreatmentReview == nil &&
        roomThemeReview == nil && pendingRoomTheme == nil && !docPickerOpen && !photoPickerOpen &&
        !cameraOpen && fileReview == nil && photoReview == nil && cameraReview == nil &&
        roomOperations.pending.isEmpty && topicOperations.pending.isEmpty &&
        threadPresentation == nil && quoteDestination == nil && quoteOpenRequest == nil &&
        oneTimeTarget == nil && oneTimeRequest == nil && deleteOwnTarget == nil
    }

    // Only an empty, unarmed composer can ever take the route to Mask Studio.
    private var mirrorMaskCanLeaveComposer: Bool {
        mirrorMaskCanReview && draftText.isEmpty && mirrorMayUsePlainDraft && draftJournal?.isCurrentOwner == true &&
        localAttachment == nil && localAttachmentCaption.isEmpty && replyReview == nil && selectedTopicId == nil
    }

    private func beginMirrorMaskControls() {
        menuOpen = false
        guard row.isGroup, row.id.hasPrefix("g_"), scenePhase == .active,
              maskReview == nil, maskDecision == nil else { return }
        trayOpen = false
        guard mirrorMaskCanReview else {
            session.toasts.show(anonNext ? "Turn off Incognito before reviewing Mask Mode." :
                "Finish the current action first. Your text can stay.")
            return
        }
        guard let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID),
              mirrorSummary(scope)?.isGroup == true else {
            session.toasts.show("This group could not be confirmed.")
            return
        }
        maskReview = MaskReview(scope: scope, action: .check, allowRouting: mirrorMaskCanLeaveComposer)
    }

    private func reviewMirrorMask(_ request: MaskReview) async {
        let scope = request.scope
        let room = scope.room, owner = scope.signed.owner
        defer { if maskReview?.id == request.id { maskReview = nil } }
        guard let store = scope.currentStore(session, requireVisible: true), store.composerOwner == owner else { return }
        let api = session.api
        func here() -> Bool {
            !Task.isCancelled && maskReview?.id == request.id && scenePhase == .active &&
            scope.visit == readVisitID && room == row.id && scope.currentStore(session, requireVisible: true) === store &&
            session.ownsSignedRoomRead(api, generation: scope.signed.epoch, store: store)
        }
        guard here(), mirrorMaskCanReview, mirrorSummary(scope)?.isGroup == true else { return }
        defer { if here() { refreshMirrorMaskHold(store, owner: owner) } }
        do {
            let pending = try store.pendingMaskStart(owner: owner, room: room)
            let known = try store.hasKnownOwnMaskHold(owner: owner, room: room)
            var completing: PulsePendingMaskStart?
            switch request.action {
            case .check: break
            case .end(let mask):
                guard known, pending == nil, mask.endedAt == nil, mask.revealedAt == nil else { throw CocoaError(.userCancelled) }
                // Only this exact session can end. Never reveal or send a message from this path.
                _ = try await api.endNativeMask(conversationId: room, id: mask.id, reveal: false)
            case .retry(let original):
                guard pending == original else { throw CocoaError(.userCancelled) }
                do {
                    _ = try await api.startNativeMask(conversationId: room, avatar: original.avatar, clientId: original.id)
                } catch let failure as PulseAPIClient.Failure where
                    (failure.code == "mask_audience" && (failure.status == 403 || failure.status == 409)) ||
                    (failure.code == "mask_start_conflict" && failure.status == 409) {
                    // A definitive refusal also needs a fresh signed status before releasing the hold.
                }
                completing = original
            }
            guard here() else { return }
            let version = store.beginOwnMaskSnapshot()
            let page = try await api.nativeMaskSessions(conversationId: room, pendingStart: completing == nil ? pending?.id : nil)
            guard here(), try store.pendingMaskStart(owner: owner, room: room) == pending else { return }
            let active = page.sessions.first { $0.endedAt == nil && $0.revealedAt == nil }
            if let pending, !page.transportAvailable, page.retiredStartClientId == pending.id {
                completing = pending
            }
            if page.authoritativeActiveSnapshot || (active != nil && completing == nil) {
                try store.applyOwnMaskSnapshot(page, owner: owner, room: room, request: version, completing: completing)
            } else if known || pending != nil {
                // An unversioned, empty disabled response cannot retire either kind of hold.
                session.toasts.show("Mask status is still unconfirmed. Your draft is kept. Check again when the service is available.")
                return
            }
            guard here(), mirrorMaskCanReview, let summary = mirrorSummary(scope), summary.isGroup else { return }
            let unresolved = try store.pendingMaskStart(owner: owner, room: room)
            if request.allowRouting && mirrorMaskCanLeaveComposer &&
                (page.transportAvailable || !page.sessions.isEmpty || unresolved != nil) {
                onMaskControls(summary)
            } else if let unresolved, page.transportAvailable {
                maskDecision = MaskReview(scope: scope, action: .retry(unresolved), allowRouting: false)
            } else if let active {
                maskDecision = MaskReview(scope: scope, action: .end(active), allowRouting: false)
            } else if known || pending != nil {
                session.toasts.show("No active mask. Your draft is kept. Nothing was sent.")
            } else if !page.transportAvailable {
                session.toasts.show("Mask Mode isn’t available in this group right now.")
            } else {
                session.toasts.show("No active mask. Finish your draft or reply before wearing a new mask.")
            }
        } catch {
            if here() { session.toasts.show("Couldn’t confirm your mask. Your draft is kept. Check again before sending.") }
        }
    }

    private func beginMirrorRoomSearch() {
        menuOpen = false
        guard quoteDestination == nil, threadPresentation == nil, !recording,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, topic: selectedTopicId) else { return }
        cancelMirrorQuoteOpen()
        searchRoomScope = scope
        activeSheet = .search
    }

    private func selectMirrorSearchResult(_ hit: WireSearchMessage) {
        guard activeSheet == .search, scenePhase == .active, session.isForeground,
              let scope = searchRoomScope, selectedTopicId == scope.topic, scope.currentStore(session) != nil,
              hit.conversationId == scope.room, scope.topic == nil || hit.topicId == scope.topic,
              !hit.id.isEmpty, !hit.id.hasPrefix("local_"), hit.isVisibleSearchHit() else { return }
        pendingRoomFocus = MirrorQuoteReview(roomView: scope, carrierID: nil, carrierTopic: hit.topicId,
                                               targetID: hit.id, expectedRootID: hit.parentId)
        activeSheet = nil
    }

    private func beginMirrorPins() {
        menuOpen = false
        guard quoteDestination == nil, threadPresentation == nil, !recording,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, topic: selectedTopicId) else { return }
        cancelMirrorQuoteOpen()
        pinnedRoomScope = scope
        activeSheet = .pinned
    }

    private func selectMirrorPinnedMessage(_ message: WireChatMessage) {
        guard activeSheet == .pinned, scenePhase == .active, session.isForeground,
              let scope = pinnedRoomScope, selectedTopicId == scope.topic, let store = scope.currentStore(session),
              message.conversationId == scope.room, !message.id.hasPrefix("local_"), let pin = message.pinnedAt,
              PulseRemediationLogic.isVisiblePreview(message),
              let current = try? store.message(id: message.id), current.pinnedAt == pin else { return }
        pendingRoomFocus = MirrorQuoteReview(roomView: scope, carrierID: nil, carrierTopic: message.topicId,
            targetID: message.id, expectedRootID: message.parentId, reviewedPinAt: pin)
        activeSheet = nil
    }

    private func queueRoomThemeFromInfo(_ scope: ReviewedRoomMediaScope) {
        guard activeSheet == .info, !dmRetired, scenePhase == .active, session.isForeground,
              scope.room == row.id, scope.visit == readVisitID, scope.currentStore(session) != nil else { return }
        pendingRoomTheme = scope
        activeSheet = nil
    }

    private func beginRoomTheme(_ reviewed: ReviewedRoomMediaScope? = nil) {
        menuOpen = false
        guard roomThemeReview == nil, roomThemeVisible, scenePhase == .active, session.isForeground,
              let prefs = session.prefs,
              prefs.holdsPersonalAppearance(for: session.api), let scope = reviewed ?? ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID),
              scope.room == row.id, scope.visit == readVisitID,
              scope.currentStore(session, requireVisible: true) != nil else { return }
        composerFocused = false
        trayOpen = false; trayEffectsOpen = false; trayCommandsOpen = false
        roomThemeReview = RoomThemeReviewPresentation(scope: scope, prefs: prefs)
        updateReadBoundary()
    }

    private func finishMirrorRoomSheet() {
        let next = pendingRoomFocus
        let theme = pendingRoomTheme
        pendingRoomFocus = nil; searchRoomScope = nil; pinnedRoomScope = nil; pendingRoomTheme = nil
        if let theme { beginRoomTheme(theme) }
        else if let next { openMirrorFocusedMessage(next) }
    }

    private func mirrorQuoteStore(_ review: MirrorQuoteReview, visible: Bool) -> PulseStore? {
        guard scenePhase == .active, session.isForeground, selectedTopicId == review.roomView.topic,
              let store = review.roomView.currentStore(session, requireVisible: visible),
              (try? store.isDmRetired(review.roomView.room)) == false else { return nil }
        if let pin = review.reviewedPinAt {
            guard let target = try? store.message(id: review.targetID), target.conversationId == review.roomView.room,
                  target.pinnedAt == pin, target.topicId == review.carrierTopic, target.parentId == review.expectedRootID,
                  PulseRemediationLogic.isVisiblePreview(target) else { return nil }
        }
        guard let carrierID = review.carrierID else { return store }
        guard let carrier = try? store.message(id: carrierID), mirrorRootIsLive(carrier), carrier.topicId == review.carrierTopic,
              let quote = carrier.replyTo, quote.id == review.targetID, quote.quoteVersion == 1,
              quote.deleted == false, quote.maskSessionId == nil, PulseRemediationLogic.isAlive(quote.expiresAt),
              quote.sourceRootId == nil || review.expectedRootID == nil || quote.sourceRootId == review.expectedRootID else { return nil }
        return store
    }

    private func mirrorQuotedTarget(_ review: MirrorQuoteReview, in store: PulseStore, parent: String?) -> WireChatMessage? {
        guard let row = try? store.message(id: review.targetID), row.conversationId == review.roomView.room,
              row.topicId == review.carrierTopic, row.parentId == parent, row.deletedAt == nil,
              row.mask == nil, row.anon != true, PulseRemediationLogic.isAlive(row.expiresAt),
              review.reviewedPinAt == nil || (row.pinnedAt == review.reviewedPinAt && row.viewOnce != true) else { return nil }
        return row
    }

    private func mirrorQuotePreview(_ review: MirrorQuoteReview) -> some View {
        let store = mirrorQuoteStore(review, visible: false)
        let message = store.flatMap { mirrorQuotedTarget(review, in: $0, parent: nil) }
        return NavigationStack {
            Group {
                if let message {
                    let preview = WireConversationSummary.preview(of: message)
                    ScrollView {
                        VStack(alignment: .leading, spacing: 10) {
                            Text(message.displayAuthorName).font(.headline)
                            Text(PulseFormat.listStamp(message.createdAt)).font(.caption).foregroundStyle(.secondary)
                            Text(preview.isEmpty ? "Attachment" : preview)
                                .textSelection(.enabled)
                                .frame(maxWidth: .infinity, alignment: .leading)
                        }
                        .padding()
                    }
                } else {
                    Text("This message is no longer available.")
                        .foregroundStyle(.secondary).padding()
                }
            }
            .navigationTitle(review.title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Back to chat") { quoteDestination = nil }
                }
            }
        }
    }

    private func openMirrorQuote(_ snippet: WireReplySnippet, in requested: WireChatMessage) {
        guard snippet.quoteVersion == 1, snippet.deleted == false, snippet.maskSessionId == nil,
              PulseRemediationLogic.isAlive(snippet.expiresAt), !snippet.id.isEmpty, !snippet.id.hasPrefix("local_"),
              quoteDestination == nil, threadPresentation == nil, activeSheet == nil, !recording,
              !roomOperations.pending.contains("open-thread"),
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, topic: selectedTopicId) else { return }
        let review = MirrorQuoteReview(roomView: scope, carrierID: requested.id, carrierTopic: requested.topicId,
                                      targetID: snippet.id, expectedRootID: snippet.sourceRootId)
        openMirrorFocusedMessage(review)
    }

    private func openMirrorFocusedMessage(_ review: MirrorQuoteReview) {
        guard activeSheet == nil, threadPresentation == nil, quoteDestination == nil, !recording,
              let store = mirrorQuoteStore(review, visible: true) else { return }
        let scope = review.roomView
        cancelMirrorQuoteOpen()
        if review.isQuote, review.expectedRootID == nil, mirrorQuotedTarget(review, in: store, parent: nil) != nil,
           topicMessages.contains(where: { $0.id == review.targetID && mirrorRootIsLive($0) }) {
            quoteJump = MirrorQuoteJump(messageId: review.targetID)
            return
        }

        let client = session.api, requestID = UUID()
        quoteOpenRequest = requestID
        quoteOpenTask = Task { @MainActor in
            defer {
                if quoteOpenRequest == requestID { quoteOpenRequest = nil; quoteOpenTask = nil }
            }
            @MainActor func current() -> Bool {
                !Task.isCancelled && quoteOpenRequest == requestID && activeSheet == nil && !recording &&
                    threadPresentation == nil && quoteDestination == nil &&
                    mirrorQuoteStore(review, visible: true) === store
            }
            do {
                let revision = session.messageRevision
                let snapshot = store.beginMessageSnapshot()
                let page = try await client.messageWindow(conversationId: scope.room, anchorId: review.targetID)
                guard current() else { return }
                guard let found = page.messages.first(where: { $0.id == review.targetID }),
                      found.topicId == review.carrierTopic, found.deletedAt == nil,
                      found.mask == nil, found.anon != true, PulseRemediationLogic.isAlive(found.expiresAt),
                      review.acceptsRoot(page.threadId),
                      review.reviewedPinAt == nil || (found.pinnedAt == review.reviewedPinAt && found.viewOnce != true) else {
                    session.toasts.show("This message is no longer available.")
                    return
                }
                if let rootID = page.threadId {
                    let validated = try await session.validatedThreadWindow(rootId: rootID, roomId: scope.room, anchorId: review.targetID)
                    guard current() else { return }
                    let summary: WireConversationSummary
                    if let cached = mirrorSummary(scope) { summary = cached }
                    else { summary = try await client.conversationDetail(id: scope.room, userId: client.userId) }
                    guard current() else { return }
                    guard summary.id == scope.room, validated.parent?.id == rootID,
                          validated.messages.contains(where: { $0.id == review.targetID }),
                          !session.threadAccessDenied(rootId: rootID),
                          let root = mirrorSource(rootID, scope: scope), root.topicId == review.carrierTopic,
                          mirrorQuotedTarget(review, in: store, parent: rootID) != nil else {
                        session.toasts.show("The quoted reply is no longer available.")
                        return
                    }
                    threadPresentation = MirrorThreadDestination(room: summary, root: root, scope: scope, initialReply: review.targetID)
                } else {
                    // A focused read is not a consumed timeline page. Only the
                    // exact row is reconciled; surrounding rows and media are not loaded.
                    if session.acceptsSyncMessage(found.id, startedAt: revision) {
                        _ = try store.mergeMessages([found], snapshotRequest: snapshot)
                    }
                    guard current() else { return }
                    guard mirrorQuotedTarget(review, in: store, parent: nil) != nil else {
                        session.toasts.show("This quoted message is no longer available.")
                        return
                    }
                    if !review.isQuote, topicMessages.contains(where: { $0.id == review.targetID && mirrorRootIsLive($0) }) {
                        quoteJump = MirrorQuoteJump(messageId: review.targetID)
                    } else {
                        quoteDestination = review
                    }
                }
            } catch {
                guard current() else { return }
                let status = (error as? PulseAPIClient.Failure)?.status
                session.toasts.show([403, 404, 410].contains(status ?? 0) ?
                    "This message is no longer available." : "Couldn’t open this message. Open it again to retry.")
            }
        }
    }

    private func scheduleReadMembersRefresh() {
        guard session.ready, session.isForeground,
              session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID),
              let viewer = session.viewer?.id, session.api.userId == viewer else { return }
        let api = session.api, epoch = session.sessionGeneration, store = session.store
        receiptMembersRefresh.request {
            guard !Task.isCancelled, session.isForeground, session.ownsSignedRoomRead(api, generation: epoch, store: store),
                  session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
            let privacyRead = session.prefs?.screenPrivacyRead(conversationId: row.id)
            do {
                let summary = try await api.conversationDetail(id: row.id, userId: viewer)
                guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store), summary.id == row.id,
                      session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) else { return }
                privacyEvidence.adopt(summary.screenPrivacy, owner: viewer, room: row.id, generation: epoch)
                if let privacyRead, let personal = summary.myScreenPrivacy {
                    session.prefs?.adoptServerScreenPrivacy(privacyRead, on: personal)
                }
                memberNames = summary.members.map { $0.name }
                memberRows = summary.members
            } catch let failure as PulseAPIClient.Failure {
                guard !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store),
                      session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID),
                      [403, 404, 410].contains(failure.status ?? 0) else { return }
                privacyEvidence.invalidate()
                memberNames = []
                memberRows = []
            } catch {
                if !Task.isCancelled, session.ownsSignedRoomRead(api, generation: epoch, store: store),
                   session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID) {
                    privacyEvidence.expireIfNeeded()
                }
            }
        }
    }

    private func resetMirrorTopics() {
        topicOperations.stop(); topicReadTicket = UUID()
        topicSigner = nil; mirrorTopics = []; selectedTopicId = nil; topicRailRevision += 1
        resetMirrorHistory()
    }

    private func refreshMirrorTopics() async {
        guard row.isGroup, !topicCreateInFlight, !topicOperations.pending.contains("topic-write"),
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID),
              let store = scope.currentStore(session, requireVisible: true) else { return }
        if topicSigner?.currentStore(session) == nil {
            topicSigner = scope
            mirrorTopics = (try? store.topics(conversationId: row.id)) ?? []
        }
        let ticket = UUID()
        topicReadTicket = ticket
        let api = session.api
        do {
            let topics = try await api.topics(conversationId: scope.room, userId: api.userId)
            guard !Task.isCancelled, topicReadTicket == ticket, scope.currentStore(session, requireVisible: true) === store,
                  !topicCreateInFlight, !topicOperations.pending.contains("topic-write"), try !store.isDmRetired(scope.room) else { return }
            try store.upsert(topics: topics, conversationId: scope.room)
            topicSigner = scope; mirrorTopics = topics
            if let selectedTopicId, !topics.contains(where: { $0.id == selectedTopicId }) {
                selectMirrorTopic(nil)
                if replyReview == nil { session.toasts.show("That topic is no longer available. Your draft is kept.") }
            }
        } catch { /* Keep the last complete signed rail if refresh is unavailable. */ }
    }

    private func selectMirrorTopic(_ id: String?) {
        guard selectedTopicId != id else { return }
        if let id {
            guard topicSigner?.currentStore(session, requireVisible: true) != nil,
                  mirrorTopics.contains(where: { $0.id == id }) else { return }
        }
        cancelMirrorQuoteOpen()
        selectedTopicId = id
        resetMirrorHistory()
        didInitialScroll = false
        visibleReadIDs = []
        quoteJump = nil
        updateReadBoundary()
        refreshRevision &+= 1
    }

    private func createMirrorTopic(_ name: String, _ icon: String) async -> Bool {
        let reviewed = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !topicCreateInFlight, !topicOperations.pending.contains("topic-write"),
              !reviewed.isEmpty, reviewed.utf16.count <= TopicBar.nameLimit,
              !reviewed.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) }),
              let scope = topicSigner, let store = scope.currentStore(session, requireVisible: true) else {
            session.toasts.show("Refresh this group and review a shorter topic name."); return false
        }
        let api = session.api
        topicReadTicket = UUID()
        topicCreateInFlight = true
        defer {
            topicCreateInFlight = false
            if scope.currentStore(session) === store { topicRailRevision &+= 1 }
        }
        do {
            let created = try await api.createTopic(conversationId: scope.room, userId: api.userId, name: reviewed, emoji: icon)
            guard !Task.isCancelled, scope.currentStore(session, requireVisible: true) === store,
                  created.name.caseInsensitiveCompare(reviewed) == .orderedSame else { return false }
            session.toasts.show("Topic is ready.")
            return true
        } catch {
            if !Task.isCancelled, scope.currentStore(session) === store {
                session.toasts.show("Topic creation wasn’t confirmed. Retry the same name.")
            }
            return false
        }
    }

    private func retireMirrorTopic(_ topic: WireTopic) {
        guard !topicCreateInFlight, let scope = topicSigner, let store = scope.currentStore(session, requireVisible: true),
              let current = mirrorTopics.first(where: { $0.id == topic.id }), current.name == topic.name, current.canRetire == true else {
            session.toasts.show("Refresh the topic list before removing it."); return
        }
        let api = session.api
        topicReadTicket = UUID()
        if topicOperations.run(key: "topic-write", operation: {
            defer { if scope.currentStore(session) === store { topicRailRevision &+= 1 } }
            do {
                guard scope.currentStore(session, requireVisible: true) === store else { return false }
                try await api.retireTopic(conversationId: scope.room, topicId: topic.id, userId: api.userId)
                guard !Task.isCancelled, scope.currentStore(session, requireVisible: true) === store else { return false }
                try store.removeTopicFromRail(topic.id, conversationId: scope.room)
                mirrorTopics.removeAll { $0.id == topic.id }
                if selectedTopicId == topic.id { selectMirrorTopic(nil) }
                session.toasts.show("Topic removed. Its messages are kept in General.")
                return true
            } catch {
                if !Task.isCancelled, scope.currentStore(session) === store {
                    session.toasts.show("Topic removal wasn’t confirmed. Refresh before trying again.")
                }
                return false
            }
        }) == nil { session.toasts.show("Wait for the current topic change to finish.") }
    }

    @ViewBuilder private var olderHistoryControl: some View {
        if historyWindow.hasMore {
            VStack(spacing: 5) {
                if historyTask != nil {
                    ProgressView("Loading earlier messages…").font(.caption)
                } else {
                    Button(olderHistoryError == nil ? "Load earlier messages" : "Retry earlier messages") {
                        loadOlderMirrorMessages()
                    }.buttonStyle(.bordered)
                    if let olderHistoryError {
                        Text(olderHistoryError).font(.caption).foregroundStyle(MirrorArt.textSoft)
                    }
                }
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 8)
        }
    }

    private func cancelMirrorOlderHistory() {
        historyGeneration = UUID()
        historyTask?.cancel()
        historyTask = nil
        historyScrollAnchor = nil
    }

    private func resetMirrorHistory() {
        cancelMirrorOlderHistory()
        historyWindow.record(cursor: nil, hasMore: false)
        historySeeded = false
        olderHistoryError = nil
    }

    private func loadOlderMirrorMessages() {
        guard scenePhase == .active, historyTask == nil, historyWindow.hasMore, roomOperations.pending.isEmpty,
              let start = historyWindow.cursor,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, topic: selectedTopicId),
              let store = scope.currentStore(session, requireVisible: true) else { return }
        let client = session.api, generation = historyGeneration
        let mutationRevision = roomOperations.settledRevision
        historyWindow.invalidateSeed()
        olderHistoryError = nil
        historyTask = Task { @MainActor in
            defer { if historyGeneration == generation { historyTask = nil } }
            @MainActor func current() -> Bool {
                !Task.isCancelled && historyGeneration == generation && scenePhase == .active &&
                    roomOperations.pending.isEmpty && roomOperations.settledRevision == mutationRevision &&
                    selectedTopicId == scope.topic && scope.currentStore(session, requireVisible: true) === store &&
                    (try? store.isDmRetired(scope.room)) == false
            }
            var cursor = start
            do {
                // Advance over hidden replies without mistaking a sparse raw page for the end.
                for _ in 0..<5 {
                    guard current() else { return }
                    let watermark = session.messageRevision
                    let snapshotRequest = store.beginMessageSnapshot()
                    let page = try await client.messages(conversationId: scope.room, limit: 40,
                        before: cursor.createdAt, topicId: scope.topic, beforeId: cursor.id)
                    guard current() else { return }
                    guard let next = PulseHistoryCursor.oldest(page.messages) else {
                        if page.hasMore { throw PulseAPIClient.Failure(kind: .validation, message: "Earlier messages did not confirm a continuation.") }
                        historyWindow.record(cursor: cursor, hasMore: false)
                        return
                    }
                    guard page.messages.allSatisfy({
                        PulseFormat.date($0.createdAt) != nil &&
                            PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id).precedes(cursor)
                    }),
                          next.precedes(cursor) else {
                        olderHistoryError = "The server repeated a history page. Your current messages are kept."
                        return
                    }
                    let eligible = page.messages.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
                    _ = try store.mergeMessages(eligible, snapshotRequest: snapshotRequest)
                    guard current() else { return }
                    let before = topicMessages
                    let visibleBefore = before.first { visibleReadIDs.contains($0.id) }?.id ?? before.first?.id
                    let committed = try store.currentMessageSnapshot(messages + eligible)
                    let pending = try PulseTextDelivery.pendingMessages(store: store, conversationId: scope.room)
                    messages = try store.projectCachedQuotes(PulseTextDelivery.timeline(committed, pending: pending))
                    historyWindow.record(cursor: next, hasMore: page.hasMore)
                    cursor = next
                    let beforeIDs = Set(before.map(\.id))
                    if topicMessages.contains(where: { !beforeIDs.contains($0.id) }) {
                        if let visibleBefore { historyScrollAnchor = MirrorQuoteJump(messageId: visibleBefore) }
                        return
                    }
                    if !page.hasMore { return }
                }
            } catch is CancellationError {
                // Navigating away is not a history error.
            } catch {
                if current() { olderHistoryError = "Couldn’t load earlier messages. Your current messages are kept." }
            }
        }
    }

    @discardableResult
    private func load() async -> Bool {
        guard scenePhase == .active, !dmRetired, let store = session.store,
              (try? store.isDmRetired(row.id)) == false else { return false }
        scheduleReadMembersRefresh()
        guard let ticket = roomOperations.beginRead() else { return false }
        let api = session.api, generation = session.sessionGeneration
        let watermark = session.messageRevision
        let snapshotRequest = store.beginMessageSnapshot()
        let requestedTopic = selectedTopicId
        let historyTicket = historyWindow.revision
        do {
            let page = try await api.messages(conversationId: row.id, topicId: requestedTopic)
            guard !dmRetired, roomOperations.accepts(ticket), selectedTopicId == requestedTopic,
                  session.ownsSignedRoomRead(api, generation: generation, store: store) else { return false }
            let pending = try PulseTextDelivery.pendingMessages(store: store, conversationId: row.id)
            let eligible = page.messages.filter { session.acceptsSyncMessage($0.id, startedAt: watermark) }
            _ = try store.mergeMessages(eligible, snapshotRequest: snapshotRequest)
            let committed = try store.currentMessageSnapshot(messages + page.messages)
            let next = PulseTextDelivery.timeline(committed, pending: pending)
            messages = try store.projectCachedQuotes(next)
            if (!historySeeded || (historyWindow.cursor == nil && !page.messages.isEmpty)),
               page.messages.allSatisfy({ PulseFormat.date($0.createdAt) != nil }),
               historyWindow.seed(cursor: PulseHistoryCursor.oldest(page.messages),
                    hasMore: page.hasMore, ifUnchanged: historyTicket) { historySeeded = true }
            loadError = nil
        } catch {
            if roomOperations.accepts(ticket), selectedTopicId == requestedTopic,
               session.ownsSignedRoomRead(api, generation: generation, store: store) {
                loadError = "Could not refresh messages. Previous messages are kept."
            }
            return false
        }
        return roomOperations.accepts(ticket) && session.ownsSignedRoomRead(api, generation: generation, store: store)
    }

    private var mirrorMayUsePlainDraft: Bool {
        treatmentReady && !treatmentNeedsReview && savedTreatment == nil && armedEffect == nil
    }

    private func restoreMirrorDraftJournal(reclaim: Bool = false) {
        guard session.ready, !dmRetired, session.isForeground,
              session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID),
              let owner = session.viewer?.id, let store = session.store, store.composerOwner == owner else { return }
        refreshMirrorMaskHold(store, owner: owner)
        if draftJournal == nil || (reclaim && draftJournal?.isCurrentOwner != true) {
            let firstVisit = draftJournal == nil
            let journal = PulseDraftJournal(store: store, conversationId: row.id)
            draftJournal = journal
            draftTreatmentStore = ObjectIdentifier(store)
            draftTreatmentGateway = session.api.baseURL
            draftText = journal.snapshot ?? (firstVisit ? (row.draft ?? "") : draftText)
        }
    }

    private func treatmentDestination() -> (owner: String, store: PulseStore)? {
        guard !dmRetired, scenePhase == .active, session.ready, session.isForeground,
              session.ownsRoomReadVisit(conversationId: row.id, entryID: readVisitID),
              draftJournal?.isCurrentOwner == true, draftTreatmentGateway == session.api.baseURL,
              let owner = session.viewer?.id, let store = session.store, store.composerOwner == owner,
              draftTreatmentStore == ObjectIdentifier(store) else { return nil }
        return (owner, store)
    }

    private func checkMirrorTreatment(reclaim: Bool = false) {
        if reclaim { restoreMirrorDraftJournal(reclaim: true) }
        guard let scope = treatmentDestination() else {
            treatmentReady = false
            if session.ready, session.isForeground, scenePhase == .active, !dmRetired {
                treatmentIssue = "The full chat couldn’t check the saved choice. Your draft is kept."
            }
            return
        }
        do {
            let checked = try scope.store.savedComposerTreatment(owner: scope.owner, room: row.id)
            let previousWasInteractive = armedEffect.flatMap(ArmedInteraction.init(rawValue:)) != nil
            savedTreatment = checked
            if let checked { armedEffect = checked.effect }
            else if previousWasInteractive && draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { armedEffect = nil }
            treatmentNeedsReview = armedEffect.flatMap(ArmedInteraction.init(rawValue:)) != nil
            if treatmentNeedsReview { anonNext = false }
            treatmentReady = true
            treatmentIssue = nil
        } catch {
            treatmentReady = false
            treatmentIssue = "The saved choice couldn’t be checked. Nothing was sent."
        }
    }

    private func replaceMirrorTreatment(_ replacement: PulseComposerTreatment?) -> Bool {
        guard treatmentReady, let scope = treatmentDestination() else {
            checkMirrorTreatment()
            return false
        }
        do {
            try scope.store.changeComposerTreatment(owner: scope.owner, room: row.id,
                expected: savedTreatment, replacement: replacement)
            savedTreatment = replacement
            treatmentNeedsReview = false
            treatmentIssue = nil
            return true
        } catch {
            treatmentReady = false
            treatmentIssue = "The saved choice changed. Check it again before sending."
            return false
        }
    }

    private func currentMirrorDraftHasNoTreatment() -> Bool {
        guard let scope = treatmentDestination() else { return false }
        do { return try scope.store.savedComposerTreatment(owner: scope.owner, room: row.id) == nil }
        catch { return false }
    }

    @ViewBuilder private var mirrorTryDraft: some View {
        if let name = armedEffect, let effect = ArmedInteraction(rawValue: name), effect != .soundword,
           effect != .whisperline || row.isDirectChat,
           roomSoundWord.allowsControls, treatmentReady, !treatmentNeedsReview, !anonNext,
           !recording, localAttachment == nil, plainTreatmentReview == nil, !maskHeldHere,
           treatmentDestination() != nil, let marker = savedTreatment, marker.effect == name,
           let receipt = draftJournal?.captureReceipt() {
            let exact = draft.trimmingCharacters(in: .whitespacesAndNewlines)
            if !exact.isEmpty, exact.utf16.count <= 2000 {
                TryDraftInteraction(session: session, treatment: effect, text: exact) {
                    roomSoundWord.allowsControls && treatmentReady && !treatmentNeedsReview && !anonNext &&
                    !recording && localAttachment == nil && plainTreatmentReview == nil && !maskHeldHere &&
                    treatmentDestination() != nil && savedTreatment == marker && armedEffect == name &&
                    draftJournal?.matches(receipt) == true &&
                    draft.trimmingCharacters(in: .whitespacesAndNewlines) == exact
                }
                .id(receipt.previewID).id(marker.id)
            }
        }
    }

    private var mirrorMayPreviewSoundWord: Bool {
        armedEffect == "soundword" && treatmentReady && !treatmentNeedsReview && !anonNext &&
        !recording && localAttachment == nil && plainTreatmentReview == nil && !trayOpen &&
        activeSheet == nil && maskReview == nil && maskDecision == nil && !maskHeldHere && treatmentDestination() != nil
    }

    @ViewBuilder private var mirrorSoundPreview: some View {
        let presentation = roomSoundWord
        if presentation.allowsControls, mirrorMayPreviewSoundWord, let marker = savedTreatment, marker.effect == "soundword",
           let receipt = draftJournal?.captureReceipt() {
            let exact = draft.trimmingCharacters(in: .whitespacesAndNewlines)
            if !exact.isEmpty {
                SoundWordBubble(content: exact, expiresAt: nil, allowWordTones: false, draftPreview: true,
                                ownsPlayback: {
                                    mirrorMayPreviewSoundWord && presentation.stillCurrent() && savedTreatment == marker &&
                                    draftJournal?.matches(receipt) == true &&
                                    draft.trimmingCharacters(in: .whitespacesAndNewlines) == exact
                                })
                    .id(receipt.previewID).id(marker.id)
                    .padding(.horizontal, 14)
            }
        }
    }

    private func reviewPlainMirrorDraft() {
        if draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty, !treatmentNeedsReview {
            if replaceMirrorTreatment(nil) { armedEffect = nil }
        } else { plainTreatmentReview = PlainTreatmentReview(marker: savedTreatment) }
    }

    @ViewBuilder private func mirrorTreatmentReviewActions(_ effect: ArmedInteraction) -> some View {
        Button("Resume \(effect.title)") {
            let exactChoice = savedTreatment.flatMap { $0.effect == effect.rawValue ? $0 : nil }
                ?? PulseComposerTreatment(effect: effect.rawValue, id: UUID())
            if replaceMirrorTreatment(exactChoice) { composerFocused = true }
        }
        .buttonStyle(.plain)
        .font(.subheadline.weight(.semibold))
        .padding(.vertical, 10)
        Button("Review plain text") { reviewPlainMirrorDraft() }
            .buttonStyle(.plain)
            .font(.subheadline)
            .padding(.vertical, 10)
    }

    // Both the tray and typed commands stop at the same reviewed composer.
    // A persisted choice surviving a failed draft rewrite must not send the command itself.
    private func prepareMirrorCommand(_ command: String, keepDraft: Bool) {
        guard mirrorMayUsePlainDraft, !maskHeldHere, maskReview == nil, maskDecision == nil,
              !anonNext, !recording, localAttachment == nil, treatmentDestination() != nil else {
            session.toasts.show("Finish the current action or remove its effect first. Your draft is kept.")
            return
        }
        switch PulseRemediationLogic.applySlash(command, privateChat: row.isDirectChat) {
        case .effect(let name, let content):
            if let interactive = ArmedInteraction(rawValue: name) {
                guard replaceMirrorTreatment(PulseComposerTreatment(effect: interactive.rawValue, id: UUID())) else { return }
            }
            armedEffect = name
            if !keepDraft { draft = content }
            composerFocused = true
        case .error(let message):
            session.toasts.show(message)
        default: break
        }
    }

    // The server requires text even if a treatment was already prepared.
    private var hasSendPayload: Bool {
        localAttachment != nil || !draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || armedEffect != nil
    }

    private func send() {
        guard !dmRetired, maskReview == nil, maskDecision == nil, !maskHeldHere else { return }
        if localAttachment != nil {sendLocalAttachment();return}
        let text = draft.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty else {
            session.toasts.show("Type a message first; the armed effect is kept.")
            return
        }
        guard treatmentReady, !treatmentNeedsReview, let scope = treatmentDestination(),
              let viewer = session.viewer, let draftJournal else {
            session.toasts.show("Review the saved choice before sending. Your draft is kept.")
            if !treatmentNeedsReview { checkMirrorTreatment() }
            return
        }
        if PulseRemediationLogic.isEffectCommand(text) {
            prepareMirrorCommand(text, keepDraft: false)
            return
        }
        let store = scope.store
        let interaction = armedEffect.flatMap(ArmedInteraction.init(rawValue:))
        if let interaction, savedTreatment?.effect != interaction.rawValue { checkMirrorTreatment(); return }
        guard armedEffect != "whisperline" || row.isDirectChat else {
            session.toasts.show("Whisperline is only for private chats.")
            return
        }
        guard armedEffect == nil || !anonNext else {
            session.toasts.show("Turn off Incognito to send interactive messages. Your draft is kept.")
            return
        }
        do {
            let review = replyReview
            let source: WireChatMessage?
            if let review {
                guard !anonNext, review.currentStore(session, requireVisible: true) === store,
                      let id = review.reply, let quoted = mirrorSource(id, scope: review), quoted.topicId == review.topic else {
                    session.toasts.show("The quoted message is unavailable. Remove the reply to send new text.")
                    return
                }
                source = quoted
            } else { source = nil }
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer, conversationId: row.id,
                content: text, effect: armedEffect, replyTo: source, topicId: review == nil ? selectedTopicId : review?.topic,
                anon: row.isGroup && anonNext, draftJournal: draftJournal, exactReply: review != nil,
                reviewedTreatmentID: savedTreatment?.id)
            acceptCarrier(message)
            if replyReview?.id == review?.id { replyReview = nil }
            draftText = ""; armedEffect = nil; savedTreatment = nil; treatmentNeedsReview = false; anonNext = false
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            refreshMirrorMaskHold(store, owner: viewer.id)
            if maskHeldHere { return }
            checkMirrorTreatment()
            session.toasts.show("Message was not queued. Your draft and effect are kept.")
        }
    }

    private func react(_ messageId: String, _ emoji: String) {
        guard !messageId.hasPrefix("local_") else {
            session.toasts.show("Wait for this queued message to be sent before reacting.")
            return
        }
        guard let requested = messages.first(where: { $0.id == messageId }), let owner = session.viewer?.id else { return }
        let reaction = PulseReactionId.normalize(emoji)
        let present = !(requested.reactions ?? []).contains { PulseReactionId.normalize($0.emoji) == reaction && $0.userIds.contains(owner) }
        let generation = session.sessionGeneration
        roomOperations.run(key: "reaction-" + messageId, operation: {
            do {
                guard generation == session.sessionGeneration else { return false }
                try await session.setReaction(requested, emoji: reaction.rawValue, present: present)
                try Task.checkCancellation()
                guard generation == session.sessionGeneration,
                      let message = try session.store?.message(id: messageId), message.conversationId == row.id else { return false }
                acceptCarrier(message)
                return true
            } catch {
                if !Task.isCancelled && generation == session.sessionGeneration {
                    session.toasts.show("Reaction was not confirmed. Refreshing its current state.")
                }
                return false
            }
        })
    }

    private func sendMirrorPaletteItem(_ body: String, effect: String) {
        guard activeSheet == .reactionObjects, let scope = reactionGalleryScope, scenePhase == .active,
              let viewer = session.viewer, let store = scope.currentStore(session, requireVisible: true),
              !anonNext, !recording, localAttachment == nil else {
            session.toasts.show("Reaction unavailable in this chat state. Your draft is unchanged.")
            return
        }
        do {
            let message = try PulseTextDelivery.enqueue(store: store, viewer: viewer, conversationId: scope.room,
                content: body, effect: effect, topicId: scope.topic)
            reactionGalleryScope = nil
            activeSheet = nil
            acceptCarrier(message)
            session.outbox?.reloadPending()
            session.flushOutbox()
        } catch {
            session.toasts.show("Reaction was not queued. Your draft is unchanged.")
        }
    }

    // MARK: R102 - tray actions (every tile a real send)

    private func closeTray() {
        withAnimation(.pulse(.pulseSnappy, reduceMotion: reduceMotion)) {
            trayOpen = false
            trayEffectsOpen = false
            trayCommandsOpen = false
        }
    }

    // R103 - the Stage/Space tiles join the session-owned voice rooms (the
    // web dispatches STAGE_OPEN_EVENT/SPACE_OPEN_EVENT; the Android mirror
    // calls onOpenLiveRoom(RoomKind)). joinStage/joinSpace own the entire
    // lifecycle (audio seat, hand protocol, optimistic positions) and the
    // root-level VoiceRoomsSurfaceHost presents the surface above every tab
    // (VR-1: membership survives chat navigation).
    private func openLiveRoom(kind: VoiceRoomSessionModel.Surface) {
        guard let rooms = session.voiceRooms else {
            session.toasts.show("Live rooms are still starting up - try again in a moment.")
            return
        }
        switch kind {
        case .stage: rooms.joinStage(conversationId: row.id)
        case .space: rooms.joinSpace(conversationId: row.id)
        default: break
        }
    }

    // R106 - the header dials: DMs ride the 1:1 engine (startOutgoing owns
    // the signaling/offline/exclusion gates and their toasts), groups ride
    // the mesh engine (startCall). The engines own every gate - this only
    // hands them the identity, the same contract the native room header uses.
    private func dialRoom(kind: CallKind) {
        PulseHaptics.tap()
        if row.isGroup {
            guard let engine = session.groupCallEngine else {
                session.toasts.show("Calls need the realtime connection - try again in a moment.")
                return
            }
            engine.startCall(kind: kind, conversationId: row.id, title: row.title)
            return
        }
        guard let engine = session.callEngine else {
            session.toasts.show("Calls need the realtime connection - try again in a moment.")
            return
        }
        guard let partner = memberRows.first(where: { $0.id != session.viewer?.id }) else {
            session.toasts.show("This chat has no one to call yet.")
            return
        }
        engine.startOutgoing(
            to: CallPeer(id: partner.id, name: partner.name, color: partner.color ?? "", avatar: partner.avatar),
            conversationId: row.id,
            kind: kind
        )
    }

    private func armedPill(icon: String, label: String, tint: Color, wash: Color, onClear: @escaping () -> Void) -> some View {
        HStack(spacing: 6) {
            Image(systemName: icon).font(.system(size: 11, weight: .bold))
            Text(label).font(.system(size: 11, weight: .bold)).lineLimit(1)
            Button(action: onClear) {
                Image(systemName: "xmark").font(.system(size: 9, weight: .bold))
            }
            .buttonStyle(.plain)
        }
        .foregroundColor(tint)
        .padding(.horizontal, 10).padding(.vertical, 6)
        .background(wash.opacity(0.1))
        .overlay(Capsule().strokeBorder(wash.opacity(0.25), lineWidth: 1))
        .clipShape(Capsule())
    }

    private var trayPanel: some View {
        let compact = roomTextSize >= .xLarge || (roomCanvasSize.width > 0 && roomCanvasSize.width < 390)
        let available = roomCanvasSize.height > 0 ? min(roomCanvasSize.height * 0.42, 440) : 200
        let shape = RoundedRectangle(cornerRadius: 24, style: .continuous)
        return ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                HStack(spacing: 8) {
                    Text("Attachments").font(.headline).accessibilityAddTraits(.isHeader)
                    Spacer(minLength: 4)
                    Button(action: closeTray) {
                        Image(systemName: "xmark")
                            .frame(width: 44, height: 44).contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Close attachments")
                }
                .foregroundStyle(MirrorArt.text)
                if trayCommandsOpen {
                    effectCommandList
                } else {
                    trayGroup("Create", createTiles, compact: compact)
                    trayGroup("Gather", gatherTiles, compact: compact)
                    trayGroup("Organise", organiseTiles, compact: compact)
                    trayGroup("Express", expressTiles, compact: compact)
                    if trayEffectsOpen {
                        effectsRow(compact: compact)
                            .padding(.bottom, 6)
                    }
                }
            }
            .padding(10)
        }
        .frame(maxHeight: available)
        .background(roomHighContrast ? MirrorArt.gapInk : MirrorArt.gapInk.opacity(0.8))
        .overlay(shape.strokeBorder(roomHighContrast ? Color.white.opacity(0.58) : MirrorArt.hairline, lineWidth: 1).allowsHitTesting(false))
        .clipShape(shape)
        .shadow(color: .black.opacity(0.3), radius: 10, y: 4)
        .padding(.horizontal, 12).padding(.bottom, 8)
        .accessibilityAction(.escape) { closeTray() }
    }

    private func trayGroup(_ title: String, _ tiles: [MirrorTrayTileSpec], compact: Bool) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title)
                .font(.caption.weight(.semibold))
                .foregroundColor(roomHighContrast ? .white : MirrorArt.textSoft)
                .padding(.horizontal, 8).padding(.vertical, 3)
                .background(Color.white.opacity(0.06))
                .clipShape(Capsule())
                .accessibilityAddTraits(.isHeader)
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 8), count: compact ? 1 : 2), spacing: 8) {
                ForEach(Array(tiles.enumerated()), id: \.offset) { _, spec in
                    MirrorTrayTile(spec: spec)
                }
            }
        }
        .padding(.bottom, 12)
    }

    // Web tile set 1:1 (trayGroups 2581-2830). R103 closes the last four
    // tiles: Whiteboard and Red packet open real mirror sheets on the live
    // APIs, Stage and Space join the session-owned voice rooms (the web
    // dispatches STAGE_OPEN_EVENT/SPACE_OPEN_EVENT; the root-level
    // VoiceRoomsSurfaceHost presents the live surface above every tab).
    // Every tile wires a real send or a real surface.
    private var createTiles: [MirrorTrayTileSpec] {
        [
            MirrorTrayTileSpec(icon:"camera",label:"Camera",help:"Take a photo and review it",tone:MirrorTrayTone.violet){
                closeTray();requestMirrorCamera()
            },
            MirrorTrayTileSpec(icon:"photo",label:"Photos",help:"Pick a photo from your library",tone:MirrorTrayTone.sky){
                closeTray()
                photoReview = beginMirrorMedia()
                if photoReview != nil { photoPickerOpen = true }
            },
            MirrorTrayTileSpec(icon:"waveform",label:"Audio file",help:"Choose an MP3, M4A or WAV",tone:MirrorTrayTone.amber){
                closeTray()
                openMirrorFile(.audio)
            },
            MirrorTrayTileSpec(icon: "doc", label: "Document", help: "Share a PDF, TXT, CSV or ZIP", tone: MirrorTrayTone.orange) {
                closeTray()
                openMirrorFile(.document)
            },
            MirrorTrayTileSpec(icon: "text.bubble", label: "Quick phrase", help: "Save lines you send often", tone: MirrorTrayTone.sky) {
                closeTray()
                activeSheet = .phrases
            },
            MirrorTrayTileSpec(icon: "chart.bar", label: "Poll", help: "Live votes in this chat", tone: MirrorTrayTone.violet) {
                closeTray()
                beginMirrorRich(.poll)
            },
            MirrorTrayTileSpec(icon: "calendar.badge.clock", label: "Schedule", help: "Send this message later", tone: MirrorTrayTone.orange) {
                closeTray()
                activeSheet = .schedule
            },
            MirrorTrayTileSpec(icon: "scribble", label: "Whiteboard", help: "Sketch together on one canvas", tone: MirrorTrayTone.amber) {
                closeTray()
                activeSheet = .whiteboard
            },
            MirrorTrayTileSpec(icon: "gift", label: "Red packet", help: "Wrap coins as a gift", tone: MirrorTrayTone.rose) {
                closeTray()
                activeSheet = .redpacket
            },
        ]
    }

    private var gatherTiles: [MirrorTrayTileSpec] {
        [
            MirrorTrayTileSpec(icon: "calendar", label: "Events", help: "Plan meetups with RSVP", tone: MirrorTrayTone.amber) {
                closeTray()
                activeSheet = .events
            },
            MirrorTrayTileSpec(icon: "waveform", label: "Stage", help: "Live audio stage for the room", tone: MirrorTrayTone.orange) {
                closeTray()
                openLiveRoom(kind: .stage)
            },
            MirrorTrayTileSpec(icon: "map", label: "Space", help: "Hang out in a spatial room", tone: MirrorTrayTone.amber) {
                closeTray()
                openLiveRoom(kind: .space)
            },
            MirrorTrayTileSpec(icon: "gamecontroller", label: "Game", help: "Start tic-tac-toe here", tone: MirrorTrayTone.violet) {
                closeTray()
                startGame()
            },
            MirrorTrayTileSpec(
                icon: "trophy", label: "Tournament", help: "Bracketed group competition", tone: MirrorTrayTone.rose,
                disabled: !row.isGroup
            ) {
                closeTray()
                activeSheet = .tournament
            },
        ]
    }

    // web groupOnly filter (chat-room.tsx:2828): Topic hides in DMs
    private var organiseTiles: [MirrorTrayTileSpec] {
        var tiles: [MirrorTrayTileSpec] = [
            MirrorTrayTileSpec(icon: "list.bullet.rectangle", label: "Kanban", help: "Group tasks on a board", tone: MirrorTrayTone.orange) {
                closeTray()
                activeSheet = .kanban
            },
        ]
        if row.isGroup {
            tiles.append(
                MirrorTrayTileSpec(icon: "tag", label: "Topic", help: "File the chat under a topic", tone: MirrorTrayTone.amber) {
                    closeTray()
                    draft = "/topic "
                    composerFocused = true
                }
            )
        }
        return tiles
    }

    // web groupOnly filter: Incognito hides in DMs; the armed state rides
    // amber (chat-room.tsx 2804-2812)
    private var expressTiles: [MirrorTrayTileSpec] {
        var tiles: [MirrorTrayTileSpec] = [
            MirrorTrayTileSpec(icon: "mic", label: "Voice note", help: "Hold-free recording with a live timer", tone: MirrorTrayTone.amber) {
                closeTray()
                startVoiceRecording()
            },
            MirrorTrayTileSpec(icon:"photo.on.rectangle",label:"GIF",help:"Choose a GIF from this device",tone:MirrorTrayTone.violet){
                closeTray()
                openMirrorFile(.gif)
            },
            MirrorTrayTileSpec(icon: "face.smiling", label: "Sticker", help: "Send a stamp from the packs", tone: MirrorTrayTone.amber) {
                closeTray()
                beginMirrorRich(.sticker)
            },
            MirrorTrayTileSpec(icon: "cube", label: "Explosive emoji", help: "Burst an emoji or send a reaction object", tone: MirrorTrayTone.violet) {
                guard scenePhase == .active, let scope = ReviewedRoomMediaScope(session: session, room: row.id,
                    visit: readVisitID, topic: selectedTopicId), !anonNext, !recording, localAttachment == nil else {
                    session.toasts.show("Finish the current action before choosing a reaction object.")
                    return
                }
                reactionGalleryScope = scope
                closeTray()
                activeSheet = .reactionObjects
            },
            MirrorTrayTileSpec(icon: "sparkles", label: "Effects", help: "Explosive letters, SoundWord, Magic Gesture and more", tone: MirrorTrayTone.violet) {
                trayEffectsOpen.toggle()
            },
            MirrorTrayTileSpec(icon: "dice", label: "Commands", help: "Prepare an effect for your draft", tone: MirrorTrayTone.orange) {
                trayCommandsOpen = true
            },
            MirrorTrayTileSpec(icon: "location", label: "Location", help: "Drop a live map pin", tone: MirrorTrayTone.orange) {
                closeTray()
                guard !anonNext, ChatLocationPrivacy.allowed,
                      let review = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID,
                                                         topic: replyReview == nil ? selectedTopicId : replyReview?.topic, reply: replyReview?.reply) else {
                    session.toasts.show("Open the original named chat and enable location sharing first."); return
                }
                if let id = review.reply, mirrorSource(id, scope: review) == nil {
                    session.toasts.show("The quoted message is unavailable. Remove the reply before sharing a pin."); return
                }
                locationReview = review
                activeSheet = .location
            },
        ]
        let interactions: [ArmedInteraction] = [.explosive, .magic, .soundword, .whisperline]
        for effect in interactions where effect != .whisperline || row.isDirectChat {
            tiles.append(MirrorTrayTileSpec(icon: effect.symbol, label: effect.title, help: effect.recipientHint, tone: MirrorTrayTone.violet) {
                guard !anonNext, !recording, localAttachment == nil, session.ready, scenePhase == .active else {
                    session.toasts.show("Finish the current action and turn off Incognito first.")
                    return
                }
                let choice = savedTreatment.flatMap { $0.effect == effect.rawValue ? $0 : nil }
                    ?? PulseComposerTreatment(effect: effect.rawValue, id: UUID())
                guard replaceMirrorTreatment(choice) else { closeTray(); return }
                armedEffect = effect.rawValue
                closeTray()
                composerFocused = true
            })
        }
        if row.isGroup && row.id.hasPrefix("g_") {
            tiles.append(MirrorTrayTileSpec(icon: "theatermasks", label: "Mask Mode",
                help: "Choose a mask for this circle", tone: MirrorTrayTone.violet) {
                closeTray()
                beginMirrorMaskControls()
            })
        } else if row.isGroup {
            tiles.append(
                MirrorTrayTileSpec(
                    icon: "theatermasks", label: "Incognito",
                    help: anonNext ? "Armed - next send is anonymous" : "Next send hides your name",
                    tone: anonNext ? MirrorTrayTone.amber : MirrorTrayTone.zinc
                ) {
                    guard anonNext || mirrorMayUsePlainDraft else {
                        closeTray()
                        session.toasts.show("Review the current message treatment before using Incognito.")
                        return
                    }
                    anonNext.toggle()
                    if anonNext { closeTray() }
                }
            )
        }
        return tiles
    }

    private var effectCommandList: some View {
        VStack(alignment: .leading, spacing: 4) {
            Button("Back to attachments") { trayCommandsOpen = false }
                .frame(minHeight: 44)
            Text("Choose an effect to prepare your draft. Nothing is sent until you tap Send.")
                .font(.footnote).foregroundStyle(.secondary)
            ForEach(PulseRemediationLogic.slashCommands.filter { $0.cmd.hasPrefix("/effects ") }) { command in
                effectCommandButton(command.cmd, detail: command.help)
            }
            if row.isDirectChat {
                effectCommandButton("/effects whisperline", detail: "A note for this private chat")
            }
        }
    }

    private func effectCommandButton(_ command: String, detail: String) -> some View {
        Button {
            guard !PulseRemediationLogic.isEffectCommand(draft) else {
                closeTray()
                session.toasts.show("Finish the command in your draft first.")
                return
            }
            prepareMirrorCommand(command, keepDraft: true)
            closeTray()
        } label: {
            VStack(alignment: .leading, spacing: 2) {
                Text(command).font(.subheadline.monospaced().weight(.medium))
                Text(detail).font(.footnote).foregroundStyle(.secondary)
            }
            .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
            .contentShape(Rectangle())
        }.buttonStyle(.plain)
    }

    // web 5218-5256: violet pills under the panel; arming closes the tray
    private func effectsRow(compact: Bool) -> some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 6), count: compact ? 1 : 2), spacing: 6) {
            ForEach(["confetti", "lasers", "echo", "sparkles"], id: \.self) { name in
                Button {
                    guard treatmentReady, !treatmentNeedsReview, savedTreatment == nil, !anonNext else {
                        closeTray()
                        session.toasts.show("Review the current treatment before choosing a different effect.")
                        return
                    }
                    armedEffect = name
                    closeTray()
                    session.toasts.show("\(name) effect armed - type a message and send")
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: effectsGlyph(name)).font(.system(size: 11, weight: .bold))
                        Text(name.capitalized).font(.footnote.weight(.semibold))
                    }
                    .foregroundColor(Color(red: 0xC4/255.0, green: 0xB5/255.0, blue: 0xFD/255.0))
                    .frame(maxWidth: .infinity, minHeight: 44)
                    .contentShape(Rectangle())
                    .background(Color(red: 0x8B/255.0, green: 0x5C/255.0, blue: 0xF6/255.0).opacity(0.1))
                    .overlay(Capsule().strokeBorder(Color(red: 0x8B/255.0, green: 0x5C/255.0, blue: 0xF6/255.0).opacity(0.25), lineWidth: 1))
                    .clipShape(Capsule())
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func effectsGlyph(_ name: String) -> String {
        switch name {
        case "confetti": return "party.popper"
        case "lasers": return "bolt"
        case "echo": return "waveform"
        default: return "sparkles"
        }
    }

    private func startGame() {
        let api = session.api
        let generation = session.sessionGeneration
        let opponent = row.isGroup ? nil : memberRows.first { $0.id != api.userId }?.id
        guard row.isGroup || opponent != nil else {
            session.toasts.show("Participant details are unavailable. Refreshing before a challenge can be sent.")
            refreshRevision &+= 1
            return
        }
        roomOperations.run(key: "game-create", operation: {
            do {
                let result = try await api.createGame(conversationId: row.id, opponentId: opponent)
                try Task.checkCancellation()
                guard generation == session.sessionGeneration, let message = result.message else { return false }
                acceptCarrier(message)
                try await api.acknowledgeGameCreation(conversationId: row.id, opponentId: opponent, receipt: result)
                try Task.checkCancellation()
                guard generation == session.sessionGeneration else { return false }
                session.toasts.show(result.replayed == true ? "Recovered the previous challenge" : "Tic-tac-toe challenge sent")
                return true
            } catch {
                if !Task.isCancelled, generation == session.sessionGeneration {
                    session.toasts.show((error as? PulseAPIClient.Failure)?.message ?? "Challenge not confirmed. Retry the same opponent to recover it.")
                }
                return false
            }
        })
    }

    private func roomReloadNotice(_ message: String) -> some View {
        PulseRecoveryNotice(message: message, actionLabel: "Retry loading messages", pinnedDark: true,
                            onAction: { refreshRevision &+= 1 })
            .padding(.horizontal, 8).padding(.vertical, 4)
    }

    private func beginMirrorRich(_ kind: MirrorRoomSheet) {
        guard !anonNext, mirrorMayUsePlainDraft, !recording, localAttachment == nil,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID,
                                                 topic: replyReview == nil ? selectedTopicId : replyReview?.topic,
                                                 reply: replyReview?.reply) else {
            session.toasts.show("Finish the current action in the original named chat first."); return
        }
        if let reply = scope.reply, mirrorSource(reply, scope: scope) == nil {
            session.toasts.show("The quoted message is unavailable. Remove the reply first."); return
        }
        richReview = scope
        activeSheet = kind
    }

    private func beginMirrorMedia() -> ReviewedRoomMediaScope? {
        restoreMirrorAttachment()
        guard !anonNext, !recording, localAttachment == nil,
              !roomOperations.pending.contains("attachment-import"), !docPickerOpen, !photoPickerOpen, !cameraOpen,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID,
                                                  topic: replyReview == nil ? selectedTopicId : replyReview?.topic, reply: replyReview?.reply) else {
            session.toasts.show(anonNext ? "Turn off Incognito before choosing an attachment." : "Finish the current action before choosing an attachment.")
            return nil
        }
        if let id = scope.reply, mirrorSource(id, scope: scope) == nil {
            session.toasts.show("The quoted message is unavailable. Remove the reply before choosing an attachment.")
            return nil
        }
        return scope
    }

    private func openMirrorFile(_ kind: ReviewedRoomMediaKind) {
        guard let scope = beginMirrorMedia() else { return }
        fileReview = (kind, scope)
        docPickerOpen = true
    }

    private func restoreMirrorAttachment() {
        if let scope = localAttachmentScope, scope.currentStore(session) == nil {
            localAttachment = nil; localAttachmentScope = nil; localAttachmentCaption = ""
        }
        guard localAttachment == nil,
              let scope = ReviewedRoomMediaScope(session: session, room: row.id, visit: readVisitID, requireVisible: false),
              let store = scope.currentStore(session), let saved = try? store.loadStagedAttachment(conversationId: row.id),
              ["image", "audio", "file"].contains(saved.kind), saved.parentId == nil else { return }
        localAttachment = saved; localAttachmentScope = scope; localAttachmentCaption = saved.caption
    }

    private func prepareMirrorAttachment(_ scope: ReviewedRoomMediaScope,
                                         importMedia: @escaping () async throws -> PreparedRoomMedia) {
        guard scope.currentStore(session) != nil, localAttachment == nil,
              !recording, !anonNext, !roomOperations.pending.contains("attachment-import") else { return }
        roomOperations.run(key: "attachment-import", operation: {
            do {
                let prepared = try await importMedia()
                try Task.checkCancellation()
                guard let store = scope.currentStore(session), localAttachment == nil,
                      !recording, !anonNext else { return false }
                let saved = try scope.stage(prepared, in: store)
                localAttachment = saved; localAttachmentScope = scope; localAttachmentCaption = saved.caption
                return true
            } catch {
                if !Task.isCancelled && scope.currentStore(session) != nil {
                    session.toasts.show((error as? PulseAPIClient.Failure)?.message ?? "This attachment couldn’t be prepared. Nothing was sent.")
                }
                return false
            }
        })
    }

    @ViewBuilder
    private func localAttachmentReview(_ saved:PulseStore.StagedAttachmentRow)->some View{
        let gif=saved.dataUrl.hasPrefix(AnuxeveGIF.prefix)
        let term = gif ? "GIF" : (saved.kind == "audio" ? "audio" : (saved.kind == "file" ? "document" : "photo"))
        VStack(alignment:.leading,spacing:6) {
            if gif {
                AnuxeveGIFPreview(key:saved.selectionId){AnuxeveGIF.parseDataURL(saved.dataUrl)}
            } else if saved.kind=="audio" {
                Label("Audio attachment",systemImage:"waveform")
                if let duration=saved.durationMs{Text("\(Int(ceil(duration/1000))) sec").font(.caption2)}
            } else if saved.kind == "file" {
                Label(saved.fileName ?? "Document", systemImage: "doc")
                if let size = saved.fileSize { Text(ByteCountFormatter.string(fromByteCount: Int64(size), countStyle: .file)).font(.caption2) }
            } else {
                MirrorStagedPhoto(dataURL:saved.dataUrl).id(saved.selectionId)
            }
            if let topic = saved.topicId {
                Text(mirrorTopics.first(where: { $0.id == topic })?.name ?? "Original topic")
                    .font(.caption2).foregroundStyle(MirrorArt.textSoft)
            } else if selectedTopicId != nil {
                Text("General").font(.caption2).foregroundStyle(MirrorArt.textSoft)
            }
            TextField("Caption (optional)",text:$localAttachmentCaption).font(.caption)
            if saved.kind == "image" && !gif {
                Toggle("View once", isOn: Binding(get: { localAttachment?.viewOnce ?? false },
                    set: { changeMirrorViewOnce($0, selection: saved.selectionId) }))
                    .font(.caption.weight(.semibold))
                Text(row.isGroup ? "Only the first recipient to open it can see the photo." : "The recipient can open this photo once.").font(.caption2).foregroundStyle(MirrorArt.textSoft)
            }
            HStack{
                Button("Send "+term){sendLocalAttachment()}
                    .disabled(maskHeldHere || maskReview != nil || maskDecision != nil)
                Button("Discard "+term,role:.destructive){discardLocalAttachment()}
            }.font(.caption.weight(.semibold))
        }.padding(12).modifier(PulseBotanicalPanelChrome())
    }

    private func requestMirrorCamera() {
        guard let scope = beginMirrorMedia() else { return }
        guard CameraPicker.isAvailable else { session.toasts.show("No camera is available. Choose a photo instead."); return }
        let ticket = UUID()
        cameraRequestID = ticket; cameraReview = scope; cameraBytes = nil
        CameraPicker.requestAccess { granted in
            Task { @MainActor in
                guard cameraRequestID == ticket, cameraReview?.id == scope.id, scope.currentStore(session) != nil else { return }
                if !granted {
                    cameraReview = nil
                    session.toasts.show("Camera access is off. Choose a photo or enable access in Settings.")
                    return
                }
                for _ in 0..<12 {
                    guard cameraRequestID == ticket, cameraReview?.id == scope.id,
                          scope.currentStore(session) != nil, UIApplication.shared.applicationState != .background else { break }
                    if scope.currentStore(session, requireVisible: true) != nil && UIApplication.shared.applicationState == .active {
                        cameraOpen = true
                        return
                    }
                    try? await Task.sleep(nanoseconds: 60_000_000)
                }
                if cameraRequestID == ticket { cameraReview = nil }
            }
        }
    }

    private func finishMirrorCamera() {
        guard let scope = cameraReview else { return }
        guard let jpeg = cameraBytes else { cameraReview = nil; return }
        guard scope.currentStore(session, requireVisible: true) != nil else { return }
        cameraReview = nil; cameraBytes = nil
        prepareMirrorAttachment(scope) { PreparedRoomMedia.photo(jpeg) }
    }

    private func changeMirrorViewOnce(_ value: Bool, selection: String) {
        guard var staged = localAttachment, staged.selectionId == selection, staged.kind == "image",
              !staged.dataUrl.hasPrefix(AnuxeveGIF.prefix), let store = localAttachmentScope?.currentStore(session, requireVisible: true)
        else { return }
        do {
            try store.editStagedAttachment(selectionId: selection, caption: localAttachmentCaption, viewOnce: value)
            staged.viewOnce = value
            localAttachment = staged
        } catch {
            session.toasts.show("View-once choice couldn't be saved. Your photo is kept.")
        }
    }

    private func sendLocalAttachment() {
        guard !maskHeldHere, maskReview == nil, maskDecision == nil else {
            session.toasts.show("Your attachment is kept. Check your mask before sending by name.")
            return
        }
        guard !anonNext, let displayed = localAttachment, !displayed.anon,
              let store = localAttachmentScope?.currentStore(session, requireVisible: true), let viewer = session.viewer else {
            restoreMirrorAttachment()
            session.toasts.show("Review the attachment in its original named chat before sending.")
            return
        }
        do {
            let caption = PulseMediaSupport.limitedCaption(localAttachmentCaption)
            try store.editStagedAttachment(selectionId: displayed.selectionId, caption: caption, viewOnce: displayed.viewOnce)
            let message = try PulseAttachmentDelivery.enqueue(store: store, viewer: viewer, conversationId: displayed.conversationId,
                content: caption, dataUrl: displayed.dataUrl,
                envelope: PulseOutboxForward(kind: displayed.kind, durationMs: displayed.durationMs,
                    fileName: displayed.fileName, fileSize: displayed.fileSize,
                    replyToId: displayed.replyToId, topicId: displayed.topicId, viewOnce: displayed.viewOnce),
                stagedSelectionId: displayed.selectionId, exactStagedAttachment: true)
            acceptCarrier(message)
            localAttachment = nil; localAttachmentScope = nil; localAttachmentCaption = ""
            session.outbox?.reloadPending(); session.flushOutbox()
        } catch {
            refreshMirrorMaskHold(store, owner: viewer.id)
            session.toasts.show("Attachment could not be queued. Your saved selection is kept.")
        }
    }

    private func discardLocalAttachment() {
        guard let saved = localAttachment, let store = localAttachmentScope?.currentStore(session, requireVisible: true) else { return }
        do {
            try store.discardStagedAttachment(conversationId: saved.conversationId, selectionId: saved.selectionId)
            localAttachment = nil; localAttachmentScope = nil; localAttachmentCaption = ""
        } catch { session.toasts.show("Attachment could not be discarded.") }
    }

    private func startVoiceRecording() {
        guard voiceRecorder == nil, let original = beginMirrorMedia() else { return }
        voiceRoomScope = original
        roomOperations.run(key: "voice-permission", operation: {
            let granted = await VoiceRecorder.requestPermission()
            guard !Task.isCancelled, original.currentStore(session, requireVisible: true) != nil,
                  voiceRoomScope?.id == original.id, scenePhase == .active else { return false }
            guard granted else {
                voiceRoomScope = nil
                session.toasts.show("Microphone access is off - enable it in Settings to record voice notes")
                return false
            }
            guard !recording, !anonNext, voiceRecorder == nil, localAttachment == nil else { return false }
            guard let store = original.currentStore(session, requireVisible: true) else { return false }
            let recorder = VoiceRecorder()
            do {
                try recorder.start { file in
                    let id = file.deletingPathExtension().lastPathComponent
                    try store.recordingJournalStart(id: id, conversationId: original.room, filePath: file.path,
                        reviewedGateway: original.signed.gateway, topicId: original.topic, replyToId: original.reply)
                    voiceJournalId = id; voiceJournalStore = store
                }
            } catch {
                retireVoiceJournal(discard: true)
                voiceRecorder = nil; voiceRoomScope = nil
                session.toasts.show((error as NSError).domain == "PulseAudio" ?
                    "Leave your call or live room before recording." : "Couldn’t start a private recording. Nothing was sent.")
                return false
            }
            voiceRecorder = recorder
            recordingStartedAt = Date(); recordSeconds = 0; recording = true
            recordTimer = Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in
                recordSeconds += 1
                if recordSeconds >= 590 { finishAndSendVoice(autoSend: false) }
            }
            return true
        })
    }

    private func finishAndSendVoice(autoSend: Bool = true) {
        guard recording, let startedAt = recordingStartedAt else { return }
        guard !anonNext, let scope = voiceRoomScope, let store = scope.currentStore(session, requireVisible: true),
              voiceJournalStore === store, let journalId = voiceJournalId
        else { cancelVoiceRecording(); return }
        let elapsedMs = Date().timeIntervalSince(startedAt) * 1000
        let durationMs = min(VoiceMath.maximumSendMs, VoiceMath.roundedDurationMs(fromElapsedMs: elapsedMs))
        voiceRecorder?.stop()
        let fileURL = voiceRecorder?.fileURL
        teardownRecording()
        voiceRoomScope = nil
        guard !VoiceMath.isTooShort(elapsedMs), let fileURL else {
            if let fileURL { try? FileManager.default.removeItem(at: fileURL) }
            retireVoiceJournal(discard: true)
            session.toasts.show("Too short - voice note discarded")
            return
        }
        do {
            let size = try fileURL.resourceValues(forKeys: [.fileSizeKey]).fileSize ?? 0
            guard (1...3_374_900).contains(size) else { throw CocoaError(.fileReadTooLarge) }
            let data = try Data(contentsOf: fileURL)
            guard data.count == size else { throw CocoaError(.fileReadCorruptFile) }
            try store.recordingJournalStopped(id: journalId)
            let prepared = PreparedRoomMedia(kind: "audio", dataUrl: PulseMediaSupport.dataUrl(mime: "audio/mp4", data: data),
                byteCount: size, name: "Voice note.m4a", durationMs: durationMs)
            let saved = try scope.stage(prepared, in: store, selectionId: journalId)
            localAttachment = saved; localAttachmentScope = scope; localAttachmentCaption = ""
            retireVoiceJournal(discard: false)
            try? FileManager.default.removeItem(at: fileURL)
            if autoSend { sendLocalAttachment() }
        } catch { session.toasts.show("The recording couldn’t be saved. Its private source is kept.") }
    }

    private func cancelVoiceRecording() {
        voiceRoomScope = nil
        voiceRecorder?.cancel()
        teardownRecording()
        // R42 - the user's discard is a durable receipt: a later sweep must
        // never resurrect this take after process death.
        retireVoiceJournal(discard: true)
    }

    /// R42 - retire the journal row for the current take: a discard marks it
    /// cancelled (the sweep completes the delete); a consume deletes it after
    /// the take was durably staged/enqueued.
    private func retireVoiceJournal(discard: Bool) {
        let id = voiceJournalId, store = voiceJournalStore
        voiceJournalId = nil; voiceJournalStore = nil
        guard let id, let store else { return }
        if discard { try? store.recordingJournalCancelled(id: id) }
        else { try? store.recordingJournalConsumed(id: id) }
    }

    private func teardownRecording() {
        recordTimer?.invalidate()
        recordTimer = nil
        voiceRecorder = nil
        recordingStartedAt = nil
        recording = false
        recordSeconds = 0
    }
}

private struct MirrorReactionChip: Identifiable {
    let emoji: String
    let count: Int
    let iReacted: Bool
    var id: String { emoji }
}

/// Section-5 "Media URL authorization/revocation": the mirror no longer hands
/// raw attachment URLs to Safari (header-less fetches bypass per-request
/// authorization and drop an OS-managed copy outside app control). The tap
/// downloads through the authenticated path and previews the local copy,
/// which dies with the sheet.
struct MirrorBubble: View {
    @Environment(\.pulseRaisedContrast) private var raisedContrast
    @Environment(\.roomThemeActionsPaused) private var themeReviewPausesActions
    private var strongerBubbleInk: Color { mine ? MirrorArt.onBubbleOut : .white }
    @ScaledMetric(relativeTo:.caption) private var senderTextSize:CGFloat=12.0
    @ScaledMetric(relativeTo:.caption2) private var statusTextSize:CGFloat=10.0
    let privateConversationID: String?
    let message: WireChatMessage
    let mine: Bool
    let isGroup: Bool
    let head: Bool
    let memberNames: [String]
    let maskAuthorName: String?
    let maskQuoteName: String?
    let receiptMembers: [WireConversationMember]
    let viewerId: String
    let bubbleMax: CGFloat
    let mediaBaseURL: URL
    // R103 - the red packet card fetches/grabs through the live API and
    // reports grab failures through the room's toast channel.
    let api: PulseAPIClient
    let onToast: (String) -> Void
    let onToggleReaction: (String) -> Void
    var openViewOnce: () -> Void = {}
    var openOrdinaryPhoto: () -> Void = {}
    var viewOnceBusy = false
    var onReply: (() -> Void)? = nil
    var onOpenThread: (() -> Void)? = nil
    var onOpenQuote: ((WireReplySnippet) -> Void)? = nil
    var hasThreadReplies = false
    var onRequestDelete:(()->Void)? = nil
    var gifSession: PulseSession? = nil
    var onPollUpdate: ((WireChatMessage) -> Void)? = nil

    @State private var stagedLetterKey: String?
    private var letterKey: String { message.conversationId + ":" + message.id + ":" + (message.editedAt ?? "") }
    private var roomLetterStage: Bool { !themeReviewPausesActions && stagedLetterKey == letterKey && message.unavailableInteraction() == nil &&
        WireChatMessage.receiptBoundEffect(message.payload) == "explosive" }

    private var receiptProjection: (label: String, seen: Bool) {
        if message.id.hasPrefix("local_") { return ("Queued", false) }
        guard message.deletedAt == nil, !message.hasUnrevealedMask else { return ("Sent", false) }
        let split = PulseRoomParityLogic.receiptSplit(
            members: receiptMembers.map { .init(id: $0.id, lastReadAtIso: $0.lastReadAt, readMembershipId: $0.readMembershipId) },
            viewerId: viewerId, createdAtIso: message.createdAt, readByMembershipIds: message.readByMembershipIds ?? [])
        guard !split.seenBy.isEmpty else { return ("Sent", false) }
        return (isGroup && !split.deliveredTo.isEmpty ? "Read by \(split.seenBy.count)" : "Seen", true)
    }

    private func attachmentURL(_ path: String) -> URL {
        mediaBaseURL.appendingPathComponent("api/uploads", isDirectory: true)
            .appendingPathComponent(String(path.split(separator: "/").last ?? ""))
    }


    private var chips: [MirrorReactionChip] {
        PulseReactionId.groups(message.reactions).map { g in
            MirrorReactionChip(emoji: g.emoji, count: g.count, iReacted: g.userIds.contains(viewerId))
        }
    }

    @ViewBuilder
    private var messageActions: some View {
        if let onReply { Button(action: onReply) { Label("Reply", systemImage: "arrowshape.turn.up.left") } }
        if let onOpenThread {
            Button(action: onOpenThread) { Label(hasThreadReplies ? "View thread" : "Reply in thread", systemImage: "bubble.left.and.bubble.right") }
        }
        if let onRequestDelete {
            Button(role: .destructive, action: onRequestDelete) { Label("Delete for everyone", systemImage: "trash") }
        }
    }

    private var bubbleShape: UnevenRoundedRectangle {
        mine
            ? UnevenRoundedRectangle(topLeadingRadius: 18, bottomLeadingRadius: 18, bottomTrailingRadius: 18, topTrailingRadius: 6)
            : UnevenRoundedRectangle(topLeadingRadius: 18, bottomLeadingRadius: 6, bottomTrailingRadius: 18, topTrailingRadius: 18)
    }

    var body: some View {
        HStack(alignment: .bottom, spacing: 0) {
            if !mine && isGroup && !roomLetterStage {
                if head {
                    // Section-5 anonymity audit: the mirror avatar obeys the anon mask.
                    Group {
                        if let mask = message.mask {
                            MirrorMaskGlyph(avatar: mask.avatar)
                        } else {
                            MirrorAvatarTile(name: message.integrationLabel ?? (message.hasUnrevealedMask || message.anon == true ? message.displayAuthorName : message.sender?.name ?? "?"), color: message.hasUnrevealedMask ? nil : message.sender?.color, isGroup: false, id: message.senderId, online: false, showPresence: false, size: 24, corner: 12,
                                avatarPath: (message.hasUnrevealedMask || message.anon == true || message.integrationLabel != nil) ? nil : message.sender?.avatar,
                                avatarSubject: message.senderId)
                        }
                    }.padding(.trailing, 6).padding(.bottom, 20)
                } else {
                    Color.clear.frame(width: 30, height: 1)
                }
            }
            VStack(alignment: mine ? .trailing : .leading, spacing: 0) {
                if message.deletedAt != nil {
                    Text("This message was deleted")
                        .font(.system(size: 13)).italic().foregroundColor(MirrorArt.faint)
                        .padding(.horizontal, 12).padding(.vertical, 8)
                        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.hairline, style: StrokeStyle(lineWidth: 1, dash: [6, 4])))
                } else if message.kind == "redpacket", let packet = PulseWave7Logic.redPacketPayload(message.payload) {
                    // R103 - a red packet renders as the web's own gradient
                    // card (redpacket-bubble.tsx), never wrapped in a chat
                    // bubble. Deleted packets keep the tombstone above.
                    MirrorRedPacketBubble(
                        packet: packet,
                        mine: message.senderId == viewerId,
                        senderName: message.sender?.name ?? "",
                        viewerId: viewerId,
                        api: api,
                        onToast: onToast
                    )
                } else {
                    VStack(alignment: .leading, spacing: 0) {
                        // R54-c: sender name INSIDE the incoming group bubble
                        if !mine, message.mask != nil, let gifSession {
                            MaskReportControl(session: gifSession, message: message)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        }
                        if let mask = message.mask, mine || head || maskAuthorName != nil {
                            Text(maskAuthorName.map { "\($0) · \(message.displayAuthorName)" } ??
                                 "\(message.displayAuthorName) · \(mask.avatar.capitalized)")
                                .privacySensitive()
                                .font(.system(size: 12, weight: .semibold))
                                .foregroundColor(mine ? MirrorArt.onBubbleOut : MirrorArt.textSoft)
                                .padding(.bottom, 2)
                                .lineLimit(1)
                        } else if let origin = message.integrationLabel {
                            Text(origin).font(.system(size: 10, weight: .semibold)).foregroundColor(MirrorArt.accent2).padding(.bottom, 2)
                        } else if !mine && isGroup && head {
                            // Section-5 anonymity audit: mirror bubbles render the
                            // masked attribution, never the raw account name.
                            Text(message.hasUnrevealedMask || message.anon == true ? message.displayAuthorName : message.sender?.name ?? "")
                                .font(.system(size: senderTextSize, weight: .semibold)).foregroundColor(MirrorArt.textSoft)
                                .padding(.bottom, 2)
                        }
                        if message.deletedAt == nil, let reply = message.replyTo {
                            TimelineView(.periodic(from: .now, by: 1)) { clock in
                                let visible = reply.presentation(at: clock.date)
                                Button {
                                    onOpenQuote?(reply)
                                } label: {
                                HStack(alignment: .top, spacing: 0) {
                                    Rectangle().fill(raisedContrast ? strongerBubbleInk : (mine ? Color.black.opacity(0.15) : MirrorArt.accent)).frame(width: 3)
                                    VStack(alignment: .leading, spacing: 1) {
                                        let showName = reply.deleted != true && PulseRemediationLogic.isAlive(reply.expiresAt)
                                        Text(showName ? (maskQuoteName ?? visible.senderName) : visible.senderName)
                                            .privacySensitive()
                                            .font(.system(size: 11, weight: .bold))
                                            .foregroundColor(raisedContrast ? strongerBubbleInk : (mine ? MirrorArt.onBubbleOut : MirrorArt.accent2))
                                        Text(visible.content)
                                            .font(.system(size: 12)).foregroundColor(raisedContrast ? strongerBubbleInk : (mine ? MirrorArt.inkSoft : MirrorArt.dim))
                                            .lineLimit(1)
                                    }
                                    .padding(.horizontal, 8).padding(.vertical, 4)
                                    Spacer(minLength: 0)
                            }
                            .background(mine ? Color.black.opacity(0.05) : Color.white.opacity(0.06))
                            .clipShape(RoundedRectangle(cornerRadius: 6))
                            .padding(.bottom, 4)
                                }
                                .buttonStyle(.plain)
                                .disabled(onOpenQuote == nil || reply.quoteVersion != 1 || reply.deleted == true ||
                                    !PulseRemediationLogic.isAlive(reply.expiresAt, now: clock.date))
                                .accessibilityHint("Open the quoted message")
                            }
                        }
                        if message.deletedAt != nil {
                            Label("Message deleted", systemImage: "trash")
                        } else if let unavailable = message.queuedInteractionLabel(viewerId: viewerId) ?? message.unavailableInteraction() {
                            Text(unavailable).font(.footnote)
                        } else if message.viewOnce == true {
                            if mine {
                                Label("View-once photo", systemImage: "lock.fill")
                            } else if message.viewedAt != nil {
                                Label("Photo opened", systemImage: "checkmark.circle")
                            } else if message.imagePath == "/api/messages/\(message.id)/view-once" {
                                Button(action: openViewOnce) {
                                    Label("Open view-once photo", systemImage: "lock.fill")
                                        .frame(minHeight: 44)
                                        .contentShape(Rectangle())
                                }
                                .buttonStyle(.plain)
                                .disabled(viewOnceBusy)
                                .accessibilityHint("Opening uses the photo’s only view.")
                            } else {
                                Label("View-once photo unavailable", systemImage: "lock.fill")
                            }
                        } else if let label = PulseAttachmentDelivery.pendingLabel(message) {
                            Label(label, systemImage: "arrow.up.doc")
                        } else if message.kind == "poll", let poll = message.poll {
                            if let gifSession {
                                MirrorReviewedPoll(session: gifSession, message: message, mine: mine, onUpdate: onPollUpdate)
                            } else {
                                PollCard(poll: poll, mine: mine, viewerId: nil, onVote: nil, onClose: nil)
                            }
                        } else if message.kind == "image", let imagePath = message.imagePath {
                            if let gif=AnuxeveGIF.uploadPath(imagePath), message.viewOnce != true {
                                if let gifSession {
                                    SignedChatGIF(session: gifSession, message: message, path: gif)
                                } else { Text("GIF unavailable").font(.caption) }
                            } else if message.id.hasPrefix("local_") {
                                Text("Photo pending").font(.caption)
                            } else if message.viewOnce != true, let gifSession {
                            ChatPhotoDownload(key:message.conversationId+"|"+message.id+"|"+imagePath){load in
                            ReviewedChatPhoto(session: gifSession, message: message, load: load) { image in
                                Image(uiImage: image).resizable().aspectRatio(contentMode: .fill)
                            } placeholder: {
                                Rectangle().fill(MirrorArt.chip)
                            }
                            .frame(maxWidth: 240, maxHeight: 300)
                            .clipShape(RoundedRectangle(cornerRadius: 12))
                            .onTapGesture(perform: openOrdinaryPhoto)
                            }
                            }
                            if !message.content.isEmpty {
                                Text(MirrorBubbleText.make(message.content, mine: mine, memberNames: memberNames))
                                    .padding(2)
                            }
                        } else if message.filePath != nil {
                            if let gifSession {
                                SignedChatDocumentButton(session: gifSession, message: message) { busy in
                                    HStack(spacing: 8) {
                                        if busy { ProgressView().controlSize(.small) }
                                        else { Image(systemName: "doc").accessibilityHidden(true) }
                                        Text(message.fileName ?? "Open document").lineLimit(2)
                                    }
                                    .foregroundStyle(mine ? MirrorArt.onBubbleOut : MirrorArt.textSoft)
                                    .padding(.horizontal, 8).frame(minHeight: 44, alignment: .leading)
                                    .contentShape(Rectangle())
                                }
                            } else { Text(message.fileName ?? "Document") }
                            if !message.content.isEmpty { Text(message.content) }
                        } else if themeReviewPausesActions, RoomThemeLook.pausesInteraction(message) {
                            Text("Message effect paused").font(.footnote)
                        } else if WireChatMessage.receiptBoundEffect(message.payload) == "soundword" {
                            SoundWordBubble(content: message.content, expiresAt: message.expiresAt)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        } else if WireChatMessage.receiptBoundEffect(message.payload) == "emoji_pop" {
                            ExplosiveEmojiBubble(emoji: message.content, expiresAt: message.expiresAt)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        } else if message.magicGesturePreview != nil, message.viewOnce != true {
                            AnuxeveInteractiveMessage(content: message.content, magic: true, mine: mine, expiresAt: message.expiresAt)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        } else if WireChatMessage.hasWhisperlineMarker(kind: message.kind, payload: message.payload) {
                            if message.mayPresentWhisperline(inPrivateConversation: privateConversationID) {
                                AnuxeveWhisperlineView(content: message.content, mine: mine, expiresAt: message.expiresAt,
                                                       requiresLiveReader: !mine, readerSession: gifSession)
                                    .id(message.id + ":" + (message.editedAt ?? ""))
                            } else {
                                Text("Private note unavailable").font(.footnote)
                            }
                        } else if message.kind == "text", message.viewOnce != true, (message.payload?.utf8.count ?? 0) <= 2048,
                                  PulseRemediationLogic.effectOfPayload(message.payload) == PulseEmojiBurstStyle.wire {
                            PulseEmojiBurstBubble(content: message.content)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        } else if message.kind == "text", message.viewOnce != true, (message.payload?.utf8.count ?? 0) <= 2048,
                                  PulseRemediationLogic.effectOfPayload(message.payload) == "explosive" {
                            AnuxeveInteractiveMessage(content: message.content, magic: false, mine: mine,
                                                       expiresAt: message.expiresAt, explosiveRoomReaderSession: gifSession)
                                .id(message.id + ":" + (message.editedAt ?? ""))
                        } else if message.audioPath != nil {
                            if let gifSession { SignedChatVoice(session: gifSession, message: message, mine: mine) }
                            else { Label("Voice note unavailable", systemImage: "waveform") }
                            if !message.content.isEmpty { Text(message.content) }
                        } else {
                            Text(MirrorBubbleText.make(message.content, mine: mine, memberNames: memberNames))
                        }
                        if mine {
                            // meta row: the read ticks
                            let receipt = receiptProjection
                            HStack(spacing: 0) {
                                Spacer(minLength: 0)
                                Text(receipt.label).font(.system(size: statusTextSize))
                                    .foregroundColor(raisedContrast ? strongerBubbleInk : nil)
                                    .padding(.trailing, 4)
                                Image(systemName: message.id.hasPrefix("local_") ? "clock" : (receipt.seen ? "checkmark.circle.fill" : "checkmark"))
                                    .font(.system(size: 12)).foregroundColor(MirrorArt.onBubbleOut)
                                    .accessibilityLabel(receipt.label)
                                if onRequestDelete != nil || onReply != nil || onOpenThread != nil {
                                    Menu { messageActions } label: {
                                        Image(systemName:"ellipsis").font(.system(size:13,weight:.semibold))
                                            .foregroundStyle(MirrorArt.onBubbleOut)
                                            .frame(width:36,height:32)
                                            .contentShape(Rectangle())
                                    }.accessibilityLabel("Message actions")
                                }
                            }
                            .modifier(RoomConfirmationInk(confirmed: receipt.seen))
                            .padding(.top, 2)
                        }
                    }
                    .padding(.horizontal, message.kind == "image" && message.imagePath != nil ? 4 : 12)
                    .padding(.vertical, message.kind == "image" && message.imagePath != nil ? 4 : 8)
                    .background(mine ? MirrorArt.bubbleOut : MirrorArt.bubbleIn)
                    .clipShape(bubbleShape)
                    .modifier(RoomConfirmationInk(confirmed:message.deletedAt != nil && !mine, tombstone: true))
                    .modifier(RoomOwnDeleteInk(id:message.id,tombstone:message.deletedAt != nil && mine))
                    .contextMenu { messageActions }
                }
                if hasThreadReplies, let onOpenThread, message.deletedAt == nil {
                    Button(action: onOpenThread) {
                        Label("View replies", systemImage: "bubble.left.and.bubble.right")
                            .font(.caption.weight(.semibold)).frame(minHeight: 36)
                    }.buttonStyle(.plain).foregroundStyle(MirrorArt.accent2)
                }
                // reactions: -mt overlap chips
                if !chips.isEmpty && message.deletedAt == nil {
                    HStack(spacing: 4) {
                        ForEach(chips) { chip in
                            Button(action: { onToggleReaction(chip.emoji) }) {
                                HStack(spacing: 2) {
                                    Image(systemName: PulseReactionId.normalize(chip.emoji).symbolName).font(.system(size: 12))
                                    if chip.count > 1 {
                                        Text("\(chip.count)")
                                            .font(.system(size: 11, weight: .semibold))
                                            .foregroundColor(chip.iReacted ? MirrorArt.accent2 : MirrorArt.textSoft)
                                    }
                                }
                                .padding(.horizontal, 6).padding(.vertical, 2)
                                .background(chip.iReacted ? Color(red: 0x1A/255, green: 0x12/255, blue: 0x0B/255).opacity(0.9) : Color(red: 0x1A/255, green: 0x12/255, blue: 0x0B/255).opacity(0.8))
                                .overlay(Capsule().strokeBorder(chip.iReacted ? MirrorArt.accent.opacity(0.45) : MirrorArt.hairline, lineWidth: 1))
                                .clipShape(Capsule())
                            }
                        }
                    }
                    .padding(mine ? .trailing : .leading, 8)
                    .offset(y: -6)
                }
            }
            .frame(maxWidth: roomLetterStage ? .infinity : bubbleMax, alignment: mine ? .trailing : .leading)
            if mine && !roomLetterStage { Color.clear.frame(width: 8) }
        }
        .frame(maxWidth: .infinity, alignment: mine ? .trailing : .leading)
        .onPreferenceChange(ExplosiveStageWidthKey.self) { on in stagedLetterKey = on ? letterKey : nil }
        .onChange(of: themeReviewPausesActions) { _, paused in if paused { stagedLetterKey = nil } }
    }
}

struct MirrorLaterView: View {
    let title: String
    var body: some View {
        VStack(spacing: 8) {
            Text(title).font(.system(size: 26, weight: .bold)).foregroundColor(MirrorArt.text)
                .frame(maxWidth: .infinity, alignment: .leading).padding(.horizontal, 20).padding(.top, 16)
            Text("Native mirror audit - this tab mirrors the web next round")
                .font(.system(size: 13)).foregroundColor(MirrorArt.dim)
            Spacer()
        }
    }
}

// R64 - room kebab + sheets (mirror parity with the web Conversation menu)

enum MirrorRoomSheet: String, Identifiable {
    case info, search, pinned
    // R102 - real tray surfaces (every one a live API send)
    case poll, schedule, phrases, sticker, events, kanban, tournament, location, reactionObjects
    // R103 - whiteboard + red packet boards/packets on the live wire
    case whiteboard, redpacket
    var id: String { rawValue }
}

private struct MirrorStagedPhoto:View {
    let dataURL:String
    @State private var image:UIImage?
    var body:some View{
        Group {
            if let image{Image(uiImage:image).resizable().scaledToFit().frame(maxWidth:240,maxHeight:160)}
            else{Label("Staged photo",systemImage:"photo")}
        }.task{
            guard dataURL.hasPrefix("data:image/jpeg;base64,"),dataURL.utf8.count<=4_500_000,
                  let data=Data(base64Encoded:String(dataURL.dropFirst("data:image/jpeg;base64,".count))) else{return}
            image=UIImage(data:data)
        }
    }
}

struct MirrorRoomKebab: View {
    let isGroup: Bool
    let muted: Bool
    let onDismiss: () -> Void
    let onRoomInfo: () -> Void
    let onRoomTheme: () -> Void
    let onMaskControls: (() -> Void)?
    let onSearch: () -> Void
    let onPinned: () -> Void
    let onMute: (String?) -> Void
    @State private var muteStrip = false

    var body: some View {
        ZStack(alignment: .topTrailing) {
            Color.black.opacity(0.001)
                .contentShape(Rectangle())
                .onTapGesture { onDismiss() }
            VStack(alignment: .leading, spacing: 0) {
                MirrorKebabRow(icon: "info.circle", label: "Room info", action: onRoomInfo)
                MirrorKebabRow(icon: "paintpalette", label: "Chat theme", action: onRoomTheme)
                if let onMaskControls {
                    MirrorKebabRow(icon:"theatermasks",label:"Mask controls",action:onMaskControls)
                }
                MirrorKebabRow(icon: "magnifyingglass", label: "Search in conversation", action: onSearch)
                MirrorKebabRow(icon: "pin", label: "Pinned messages", action: onPinned)
                if muteStrip {
                    MirrorPanelHint("Mute for")
                    HStack(spacing: 4) {
                        ForEach(["8h", "1w", "Always"], id: \.self) { preset in
                            Button {
                                onDismiss()
                                onMute(preset == "8h" ? "8h" : preset == "1w" ? "1w" : "always")
                            } label: {
                                Text(preset)
                                    .font(.system(size: 12, weight: .semibold)).foregroundColor(MirrorArt.textSoft)
                                    .frame(maxWidth: .infinity).frame(height: 30)
                                    .background(MirrorArt.glass7)
                                    .clipShape(RoundedRectangle(cornerRadius: 8))
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 8).padding(.bottom, 8)
                } else {
                    MirrorKebabRow(
                        icon: muted ? "bell" : "bell.slash",
                        label: muted ? "Unmute notifications" : "Mute notifications",
                        action: { muted ? onMute(nil) : (muteStrip = true) }
                    )
                }
            }
            .frame(width: 224)
            .modifier(MirrorSeasonalMenuChrome())
            .padding(.trailing, 8)
            .padding(.top, 62)
            .shadow(color: .black.opacity(0.5), radius: 16, y: 8)
        }
    }
}

@MainActor
private struct MirrorSignedRoomSearch: View {
    @ObservedObject var session: PulseSession
    let scope: ReviewedRoomMediaScope
    let onOpen: (WireSearchMessage) -> Void
    @Environment(\.scenePhase) private var scenePhase
    @State private var text = ""
    @State private var results: [WireSearchMessage] = []
    @State private var resultRevisions: [String: UInt64] = [:]
    @State private var scopeRetired = false
    @State private var confirmedQuery = Data()
    @State private var next: String?
    @State private var consumed = Set<String>()
    @State private var busy = false
    @State private var errorText: String?
    @State private var request = UUID()
    @State private var retry = UUID()
    @State private var moreTask: Task<Void, Never>?

    private struct Key: Equatable { let query: Data; let retry: UUID }
    private var needle: String { text.trimmingCharacters(in: .whitespacesAndNewlines) }
    private var key: Key { Key(query: Data(needle.utf8), retry: retry) }
    private var active: Bool {
        guard !scopeRetired, scenePhase == .active, session.isForeground, let store = scope.currentStore(session) else { return false }
        return (try? store.isDmRetired(scope.room)) == false
    }

    var body: some View {
        MirrorPanel(title: scope.topic == nil ? "Search in conversation" : "Search in topic") {
            MirrorPanelSearch(query: $text)
            MirrorPanelScroll {
                TimelineView(.periodic(from: .now, by: 1)) { clock in
                    LazyVStack(alignment: .leading, spacing: 8) {
                        if !active { MirrorPanelHint("Reopen search from this chat.") }
                        else if needle.isEmpty { MirrorPanelHint("Enter words or a filename.") }
                        else if needle.utf16.count > 64 { MirrorPanelHint("Use 64 characters or fewer.") }
                        else if confirmedQuery != key.query { ProgressView("Searching…") }
                        else {
                            let live = results.filter { $0.isVisibleSearchHit(now: clock.date) }
                            if busy && live.isEmpty { ProgressView("Searching…") }
                            if !busy && live.isEmpty && next == nil && errorText == nil { MirrorPanelHint("No matches found.") }
                            ForEach(live, id: \.id) { hit in
                                Button {
                                    guard active, confirmedQuery == key.query,
                                          results.contains(hit), hit.isVisibleSearchHit(), let revision = resultRevisions[hit.id],
                                          session.acceptsPrivateSearchHit(hit, startedAt: revision) else { return }
                                    onOpen(hit)
                                } label: {
                                    VStack(alignment: .leading, spacing: 3) {
                                        Text(hit.searchSenderName + " · " + MirrorRowTime.short(hit.createdAt ?? ""))
                                            .font(.caption).foregroundStyle(MirrorArt.faint)
                                        Text(hit.content.flatMap { $0.isEmpty ? nil : $0 } ?? hit.fileName ?? "Attachment")
                                            .font(.subheadline).foregroundStyle(MirrorArt.textSoft).lineLimit(3)
                                    }.frame(maxWidth: .infinity, alignment: .leading).padding(.vertical, 5)
                                }.buttonStyle(.plain).accessibilityHint("Opens this message in Mirror")
                            }
                            if let errorText {
                                Text(errorText).font(.caption).foregroundStyle(MirrorArt.textSoft)
                                Button("Retry") { if next != nil { startMore() } else { retry = UUID() } }
                                    .disabled(busy)
                            } else if next != nil {
                                Button(busy ? "Loading…" : "More results", action: startMore).disabled(busy)
                            }
                        }
                    }.padding(.horizontal, 8)
                }
            }
        }
        .task(id: key) {
            moreTask?.cancel(); moreTask = nil; request = UUID()
            let current = key
            results = []; resultRevisions = [:]; next = nil; confirmedQuery = Data()
            consumed.removeAll(); errorText = nil; busy = false
            guard active, !needle.isEmpty, needle.utf16.count <= 64 else { return }
            do { try await Task.sleep(nanoseconds: 320_000_000) } catch { return }
            guard !Task.isCancelled, current == key, active else { return }
            confirmedQuery = current.query
            await load(query: needle, expected: current, cursor: nil)
        }
        .onReceive(session.messageVisibilityClock) { _ in
            results.removeAll { hit in
                guard let revision = resultRevisions[hit.id] else { return true }
                return !session.acceptsPrivateSearchHit(hit, startedAt: revision)
            }
        }
        .onReceive(session.inboxSnapshots) { rooms in
            if !rooms.contains(where: { $0.id == scope.room }) {
                scopeRetired = true; results = []; request = UUID()
                moreTask?.cancel(); moreTask = nil
            }
        }
        .onDisappear { request = UUID(); moreTask?.cancel(); moreTask = nil }
    }

    private func startMore() {
        guard active, !busy, let cursor = next, confirmedQuery == key.query else { return }
        let submitted = needle, expected = key
        moreTask?.cancel()
        moreTask = Task { await load(query: submitted, expected: expected, cursor: cursor) }
    }

    private func load(query: String, expected: Key, cursor: String?) async {
        guard active, expected == key, let store = scope.currentStore(session) else { return }
        let client = session.api, stamp = UUID(), watermark = session.messageRevision
        request = stamp; busy = true; errorText = nil
        defer { if request == stamp { busy = false } }
        func current() -> Bool {
            !Task.isCancelled && request == stamp && active && expected == key && scope.currentStore(session) === store
        }
        do {
            let page = try await client.searchMessages(query, cursor: cursor, room: scope.room, topic: scope.topic)
            guard current() else { return }
            let incoming = page.messages ?? []
            let known = Set(results.map(\.id))
            let priorTail = results.last.flatMap { hit in hit.createdAt.map { PulseHistoryCursor(createdAt: $0, id: hit.id) } }
            let nextHead = incoming.first.flatMap { hit in hit.createdAt.map { PulseHistoryCursor(createdAt: $0, id: hit.id) } }
            guard (page.nextCursor.map { !consumed.contains($0) } ?? true),
                  incoming.allSatisfy({ !known.contains($0.id) }),
                  priorTail == nil || nextHead == nil || nextHead!.precedes(priorTail!) else {
                errorText = "Search returned a repeated page. Your earlier results are kept."
                return
            }
            if let cursor { consumed.insert(cursor) }
            let eligible = incoming.filter { session.acceptsPrivateSearchHit($0, startedAt: watermark) }
            for hit in eligible { resultRevisions[hit.id] = watermark }
            results.append(contentsOf: eligible)
            next = page.nextCursor
        } catch {
            if current() { errorText = "Couldn’t confirm this search. Please try again." }
        }
    }
}

/// The primary chat presents the same confirmed editor as an anchored chat, never an independent
/// preferences writer. This info sheet may obscure—but cannot replace—the originating chat visit.
@MainActor
private struct MirrorPersonalRoomThemeEntry:View {
    let room:String
    let visit:UUID
    @ObservedObject var session:PulseSession
    @ObservedObject var prefs:PulsePrefs
    let open: (ReviewedRoomMediaScope) -> Void
    @Environment(\.scenePhase) private var phase
    @State private var issue:String?
    private func current(_ scope:ReviewedRoomMediaScope)->Bool {
        phase == .active && session.isForeground && session.prefs === prefs && prefs.holdsPersonalAppearance(for:session.api) &&
        scope.room==room && scope.visit==visit && scope.currentStore(session) != nil
    }
    var body:some View {
        VStack(alignment:.leading,spacing:4) {
            Button {
                guard let scope=ReviewedRoomMediaScope(session:session,room:room,visit:visit,requireVisible:false),
                      current(scope) else{issue="Reopen this chat to change its theme.";return}
                issue=nil;open(scope)
            } label:{
                HStack(spacing:12) {
                    Image(systemName:"paintpalette").foregroundStyle(MirrorArt.controlAccent).accessibilityHidden(true)
                    VStack(alignment:.leading,spacing:3) {
                        Text("Chat theme").font(.subheadline.weight(.semibold))
                        Text("Wallpaper and tint, just for you in this chat.").font(.caption).foregroundStyle(.secondary)
                    }
                    Spacer(minLength:8)
                    Image(systemName:"chevron.forward").font(.caption).accessibilityHidden(true)
                }.frame(maxWidth:.infinity,minHeight:48,alignment:.leading).contentShape(Rectangle())
            }.buttonStyle(.plain)
            if let issue { Text(issue).font(.caption).foregroundStyle(.secondary) }
        }
        .onChange(of:session.sessionGeneration){_,_ in issue=nil}
    }
}

struct MirrorRoomSheetView: View {
    let sheet: MirrorRoomSheet
    let row: MirrorViewModel.MirrorRow
    let readVisit:UUID
    @ObservedObject var session: PulseSession
    let messages: [WireChatMessage]
    let memberRows: [WireConversationMember]
    // R102 - the tray surfaces read the live draft (schedule) and push
    // inserts/sends back into the room (topic/commands/phrases, reload).
    var draftText: String = ""
    var schedulingSupported = true
    var namedObjectsSupported: Bool = false
    var richReview: ReviewedRoomMediaScope?
    var locationReview: ReviewedRoomMediaScope?
    var searchScope: ReviewedRoomMediaScope?
    var onSearchResult: (WireSearchMessage) -> Void = { _ in }
    var pinnedScope: ReviewedRoomMediaScope?
    var onOpenPin: (WireChatMessage) -> Void = { _ in }
    var canShareLocation: () -> Bool = { false }
    var onInsertDraft: (String) -> Void = { _ in }
    var onSent: () -> Void = {}
    var onLeftGroup: () -> Void = {}
    var onOpenRoomTheme: (ReviewedRoomMediaScope) -> Void = { _ in }
    var captureScheduledDraft: () -> PulseDraftReceipt? = { nil }
    var onScheduled: (String, PulseDraftReceipt?) -> Void = { _, _ in }
    var onCreated: (WireChatMessage) -> Void = { _ in }
    var onSendReactionObject: (PulseReactionObject) -> Void = { _ in }
    var onSendEmojiPop: (String) -> Void = { _ in }
    @Environment(\.dismiss) private var dismiss
    @State private var pinned: [WireChatMessage]?
    @State private var pinError: String?
    @State private var pinBusy = false
    @State private var pinRequest = UUID()
    @State private var pinEpoch: UUID?
    @State private var previewNow = Date()

    var body: some View {
        // R104 - one chrome per sheet: every case owns its MirrorPanel. The
        // old outer wrapper stacked a second identical panel around each
        // R102 builder (double title bar, double X, double background).
        // Group carries the switch (ViewBuilder buildEither) so the shared
        // modifiers chain on one view.
        Group {
        switch sheet {
        case .info:
            MirrorPanel(title: row.isGroup ? "Group info" : "Chat info") {
                MirrorPanelScroll {
                    if row.isGroup, row.id.hasPrefix("g_") {
                        let admin = memberRows.contains { $0.id == session.viewer?.id && $0.role == "admin" }
                        MirrorNativeGroupPhotoEditor(session: session, room: row.id, title: row.title, currentPhoto: row.groupPhoto,
                            canEdit: admin, onChanged: onSent)
                        if admin {
                            MirrorNativeGroupMetadataEditor(session: session, room: row.id, onChanged: onSent)
                            MirrorNativeGroupInviteEditor(session: session, room: row.id)
                        }
                        MirrorNativeGroupMembershipEditor(session: session, room: row.id, members: memberRows,
                            canAdd: admin, onChanged: onSent, onLeft: onLeftGroup)
                    }
                    NativeDisappearingTimer(room: row.id, session: session, onChanged: onSent)
                    if let settings = session.prefs {
                        MirrorPersonalRoomThemeEntry(room:row.id,visit:readVisit,session:session,prefs:settings,open:onOpenRoomTheme)
                        MirrorScreenSecurityEditor(room: row.id, settings: settings, session: session, onChanged: onSent)
                    }
                    if row.isDirectChat {
                        AnuxeveDmDeletionSection(session: session, room: row.id, embedded: true)
                            .padding(.vertical, 12)
                    }
                    ForEach(memberRows, id: \.id) { member in
                        HStack {
                            MirrorPanelUserRow(
                                name: member.name,
                                color: member.color,
                                isGroup: false,
                                id: member.id,
                                subtitle: member.id == session.api.userId ? "you" : (member.role == "admin" ? "Admin" : ""),
                                onTap: {}
                            )
                            if row.isGroup, row.id.hasPrefix("g_"), member.id != session.viewer?.id,
                               ["admin", "member"].contains(member.role ?? ""),
                               memberRows.contains(where: { $0.id == session.viewer?.id && $0.role == "admin" }) {
                                MirrorNativeMemberActions(session: session, room: row.id, member: member, onChanged: onSent)
                            }
                        }
                    }
                }
            }
        case .search:
            if let searchScope {
                MirrorSignedRoomSearch(session: session, scope: searchScope, onOpen: onSearchResult)
            } else {
                MirrorPanel(title: "Search in conversation") {
                    MirrorPanelHint("Close search and reopen it from this chat.")
                }
            }
        case .pinned:
            MirrorPanel(title: "Pinned messages") {
                MirrorPanelScroll {
                    if let pinError {
                        Button(pinError + " Retry") { Task { await loadPins() } }
                            .foregroundColor(MirrorArt.accent).disabled(pinBusy)
                    }
                    if let pins = pinned {
                        if pins.isEmpty {
                            MirrorPanelHint("Nothing pinned yet")
                        }
                        ForEach(pins, id: \.id) { message in
                            HStack(alignment: .top, spacing: 8) {
                                Button { onOpenPin(message) } label: {
                                    VStack(alignment: .leading, spacing: 2) {
                                        Text(WireConversationSummary.preview(of: message))
                                            .font(.system(size: 13)).foregroundColor(MirrorArt.textSoft).lineLimit(2)
                                        Text(MirrorRowTime.short(message.createdAt))
                                            .font(.system(size: 10)).foregroundColor(MirrorArt.faint)
                                    }.frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                                        .contentShape(Rectangle())
                                }
                                .buttonStyle(.plain)
                                .accessibilityHint("Opens the currently pinned message")
                                .disabled(pinBusy || message.mask != nil || message.anon == true)
                                Button {
                                    Task { await unpin(message) }
                                } label: {
                                    Image(systemName: "pin.slash").font(.system(size: 13)).foregroundColor(MirrorArt.dim)
                                        .frame(width: 44, height: 44)
                                }
                                .buttonStyle(.plain)
                                .accessibilityLabel("Remove reviewed pin")
                                .disabled(pinBusy)
                            }
                            .padding(.horizontal, 8).padding(.vertical, 6)
                        }
                    } else if pinError == nil {
                        MirrorPanelHint("Loading pins\u{2026}")
                    }
                }
                .task { await loadPins() }
            }
        // R102 - the tray surfaces (self-chromed builders)
        case .poll:
            if namedObjectsSupported, let richReview {
                MirrorPollBuilder(session: session, scope: richReview, onSent: onSent)
            } else {
                MirrorPanel(title: "New poll") {
                    MirrorPanelHint("This poll composer sends a named poll. Turn off anonymous mode and effects first; your draft is unchanged.")
                }
            }
        case .schedule:
            if schedulingSupported {
                MirrorScheduleBuilder(session: session, row: row, draftText: draftText, onSent: onSent,
                    captureDraft: captureScheduledDraft, onScheduled: onScheduled)
            } else {
                MirrorPanel(title: "Schedule a message") {
                    MirrorPanelHint("Scheduling supports plain named messages in General. Your draft is unchanged.")
                }
            }
        case .phrases:
            MirrorPhrasesBuilder(session: session, onInsert: onInsertDraft)
        case .sticker:
            if namedObjectsSupported, let richReview {
                MirrorStickerBuilder(session: session, scope: richReview, onCreated: onCreated)
            }
        case .reactionObjects:
            MirrorPanel(title: "Reaction objects") {
                MirrorPanelScroll {
                    MirrorPanelHint("Explosive emoji send separately and leave your draft intact.")
                    ExplosiveEmojiSelection(onSend: onSendEmojiPop)
                    ForEach(PulseReactionObject.allCases, id: \.rawValue) { reaction in
                        HStack(spacing: 12) {
                            if let poster = reaction.poster {
                                Image(uiImage: poster).resizable().scaledToFit()
                                    .frame(width: 52, height: 52).accessibilityHidden(true)
                            }
                            Text(reaction.rawValue).foregroundStyle(MirrorArt.text)
                            Spacer(minLength: 8)
                            Button("Send") { onSendReactionObject(reaction) }
                                .buttonStyle(.bordered).tint(MirrorArt.accent2)
                                .frame(minHeight: 44)
                                .accessibilityLabel("Send " + reaction.rawValue)
                        }
                        .padding(.vertical, 4)
                    }
                }
            }
        case .events:
            MirrorEventsBuilder(session: session, row: row, onSent: onSent)
        case .kanban:
            MirrorKanbanBuilder(session: session, row: row, onSent: onSent)
        case .tournament:
            MirrorTournamentBuilder(session: session, row: row, onSent: onSent, onCreated: onCreated)
        case .location:
            if let review = locationReview {
                MirrorLocationBuilder(session: session, review: review, canShare: canShareLocation, onCreated: onCreated)
            }
        case .whiteboard:
            MirrorWhiteboardBoardView(session: session, row: row)
        case .redpacket:
            MirrorRedPacketComposerView(session: session, row: row, onCreated: onCreated)
        }
        }
        .onReceive(session.messageVisibilityClock) { now in
            previewNow = now
            reconcilePins()
        }
        .onChange(of: messages) { _ in reconcilePins() }
        .onDisappear { pinRequest = UUID() }
    }

    private func reconcilePins() {
        guard pinEpoch == session.sessionGeneration else { pinned = nil; return }
        pinned = pinned?.map { message in
            (try? session.store?.message(id: message.id)) ?? messages.first(where: { $0.id == message.id }) ?? message
        }.filter { $0.pinnedAt != nil && PulseRemediationLogic.isVisiblePreview($0, now: previewNow) }
    }

    private func loadPins() async {
        guard session.ready, !pinBusy, let scope = pinnedScope, let store = scope.currentStore(session) else { return }
        let epoch = session.sessionGeneration, ticket = UUID(), watermark = session.messageRevision
        let client = session.api
        let snapshotRequest = store.beginMessageSnapshot()
        pinRequest = ticket
        pinEpoch = epoch
        pinError = nil
        do {
            let fresh = try await client.pinnedMessages(conversationId: row.id, userId: client.userId)
            guard !Task.isCancelled, pinRequest == ticket, scope.currentStore(session) === store else { return }
            let changed = session.changedMessageIDs(since: watermark)
            pinned = try store.applyPinSnapshot(conversationId: row.id, messages: fresh,
                excluding: changed, snapshotRequest: snapshotRequest).pins
            reconcilePins()
        } catch {
            guard !Task.isCancelled, pinRequest == ticket, session.ownsSignedRoomRead(client, generation: epoch, store: store) else { return }
            pinError = "Couldn't load pinned messages."
        }
    }

    private func unpin(_ message: WireChatMessage) async {
        guard !pinBusy, let scope = pinnedScope, scope.currentStore(session) != nil else { return }
        pinBusy = true
        pinRequest = UUID() // A pending GET must not restore this selection.
        let epoch = session.sessionGeneration
        defer { pinBusy = false }
        do {
            _ = try await session.mutateMessage(message, action: .unpin)
            try Task.checkCancellation()
            guard session.sessionGeneration == epoch else { return }
            reconcilePins()
            pinError = nil
        } catch is CancellationError {
        } catch {
            guard session.sessionGeneration == epoch else { return }
            pinError = error.localizedDescription
        }
    }

}

// MARK: R102 - tray shared atoms + real surfaces

/// Web tray tone palette (chat-room.tsx trayGroups) - the dark-mode 400 stops.
private enum MirrorTrayTone {
    static let orange = Color(red: 0xFB/255.0, green: 0x92/255.0, blue: 0x3C/255.0) // orange-400
    static let sky = Color(red: 0x38/255.0, green: 0xBD/255.0, blue: 0xF8/255.0) // sky-400
    static let violet = Color(red: 0xA7/255.0, green: 0x8B/255.0, blue: 0xFA/255.0) // violet-400
    static let amber = Color(red: 0xFB/255.0, green: 0xBF/255.0, blue: 0x24/255.0) // amber-400
    static let rose = Color(red: 0xFB/255.0, green: 0x71/255.0, blue: 0x85/255.0) // rose-400
    static let zinc = Color(red: 0xA1/255.0, green: 0xA1/255.0, blue: 0xAA/255.0) // zinc-400
}

/// One attachments-tray tile spec (web TrayTile): glyph, copy, tone, action.
private struct MirrorTrayTileSpec {
    let icon: String
    let label: String
    let help: String
    let tone: Color
    var disabled: Bool = false
    let run: () -> Void
    init(icon: String, label: String, help: String, tone: Color, disabled: Bool = false, run: @escaping () -> Void) {
        self.icon = icon
        self.label = label
        self.help = help
        self.tone = tone
        self.disabled = disabled
        self.run = run
    }
}

/// One attachments-tray tile (web 5173-5192): 36pt tone chip + 12.5pt
/// semibold label + 10pt faint help on a white/5 hairline card.
private struct MirrorTrayTile: View {
    let spec: MirrorTrayTileSpec
    @Environment(\.pulseRaisedContrast) private var highContrast

    var body: some View {
        Button(action: spec.run) {
            HStack(spacing: 10) {
                Circle()
                    .fill(spec.tone.opacity(0.1))
                    .frame(width: 36, height: 36)
                    .overlay(
                        Image(systemName: spec.icon)
                            .font(.system(size: 15))
                            .foregroundColor(spec.tone)
                            .accessibilityHidden(true)
                    )
                VStack(alignment: .leading, spacing: 2) {
                    Text(spec.label)
                        .font(.subheadline.weight(.semibold))
                        .foregroundColor(MirrorArt.text)
                        .fixedSize(horizontal: false, vertical: true)
                    Text(spec.help)
                        .font(.caption)
                        .foregroundColor(highContrast ? .white.opacity(0.88) : MirrorArt.textSoft)
                        .fixedSize(horizontal: false, vertical: true)
                }
                Spacer(minLength: 0)
            }
            .padding(.horizontal, 10).padding(.vertical, 8)
            .frame(minHeight: 44)
            .contentShape(Rectangle())
            .background(Color.white.opacity(0.05))
            .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.hairline, lineWidth: 1))
            .clipShape(RoundedRectangle(cornerRadius: 16))
            .opacity(spec.disabled && !highContrast ? 0.62 : 1.0)
        }
        .buttonStyle(.plain)
        .disabled(spec.disabled)
    }
}

/// The recording bar that replaces the composer while a voice note records
/// (web recording UI + the Android R101 bar): pulsing red dot, live timer,
/// cancel X, send plane.
private struct MirrorRecordingBar: View {
    let seconds: Int
    let onCancel: () -> Void
    let onSend: () -> Void
    @State private var pulse = false

    var body: some View {
        HStack(spacing: 10) {
            Circle()
                .fill(MirrorArt.red)
                .frame(width: 14, height: 14)
                .opacity(pulse ? 1.0 : 0.3)
                .onAppear {
                    withAnimation(.easeInOut(duration: 0.7).repeatForever(autoreverses: true)) {
                        pulse = true
                    }
                }
            Text(String(format: "Recording voice note - %02d:%02d", seconds / 60, seconds % 60))
                .font(.system(size: 13, weight: .semibold))
                .foregroundColor(MirrorArt.textSoft)
            Spacer(minLength: 0)
            Button(action: onCancel) {
                Image(systemName: "xmark").font(.system(size: 15)).foregroundColor(MirrorArt.textSoft)
                    .frame(width: 44, height: 44)
                    .background(MirrorArt.glass7)
                    .clipShape(Circle())
            }
            .buttonStyle(.plain)
            Button(action: onSend) {
                Image(systemName: "paperplane.fill").font(.system(size: 17)).foregroundColor(MirrorArt.text)
                    .frame(width: 44, height: 44)
                    .background(MirrorArt.glass7)
                    .overlay(Circle().strokeBorder(MirrorArt.hairline, lineWidth: 1))
                    .clipShape(Circle())
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 4).padding(.vertical, 6)
        .frame(minHeight: 48)
        .background(MirrorArt.glass7)
        .overlay(Capsule().strokeBorder(MirrorArt.hairline, lineWidth: 1))
        .clipShape(Capsule())
    }
}

/// Compact dark field for the tray builders.
private struct MirrorTrayField: View {
    let placeholder: String
    @Binding var text: String
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme

    var body: some View {
        TextField(placeholder, text: $text, axis: .vertical)
            .font(.system(size: 14)).foregroundColor(MirrorArt.text)
            .lineLimit(1...3)
            .tint(botanicalTheme.seasonalAppearance == nil ? Color.accentColor : MirrorArt.controlAccent)
            .padding(.horizontal, 14).padding(.vertical, 10)
            .background(MirrorArt.controlField)
            .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(MirrorArt.controlRim, lineWidth: 1))
            .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}

/// Accent action pill for the tray builders.
private struct MirrorTrayAction: View {
    let label: String
    var disabled = false
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Text(label)
                .font(.system(size: 14, weight: .bold))
                .foregroundColor(disabled ? MirrorArt.textSoft : MirrorArt.pillInk)
                .frame(maxWidth: .infinity).frame(height: 44)
                .background(disabled ? MirrorArt.controlField : MirrorArt.controlAccent)
                .clipShape(Capsule())
        }
        .buttonStyle(PulseButtonStyle())
        .disabled(disabled)
    }
}

/// Poll surface - POST /api/conversations/{id}/poll (question + 2-4 options).
private struct MirrorPollBuilder: View {
    @ObservedObject var session: PulseSession
    let scope: ReviewedRoomMediaScope
    let onSent: () -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var question = ""
    @State private var options: [String] = ["", "", "", ""]
    @State private var busy = false

    var body: some View {
        MirrorPanel(title: "New poll") {
            VStack(alignment: .leading, spacing: 10) {
                MirrorPanelHint("QUESTION")
                MirrorTrayField(placeholder: "Ask the room...", text: $question)
                MirrorPanelHint("OPTIONS - FIRST TWO REQUIRED")
                ForEach(0..<4, id: \.self) { i in
                    MirrorTrayField(placeholder: "Option \(i + 1)", text: $options[i])
                }
                MirrorTrayAction(label: "Post poll", disabled: !valid || busy) { send() }
            }
        }
    }

    private var valid: Bool {
        !question.trimmingCharacters(in: .whitespaces).isEmpty
            && options.prefix(2).allSatisfy { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
    }

    private func send() {
        guard !busy else { return }
        guard let viewer = session.viewer, let store = scope.currentStore(session, requireVisible: true) else {
            session.toasts.show("Local storage is not ready. Nothing was queued.")
            return
        }
        busy = true
        let q = question.trimmingCharacters(in: .whitespacesAndNewlines)
        let opts = options.map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }.filter { !$0.isEmpty }
        do {
            let source = try scope.reply.map { id -> WireChatMessage in
                guard let message = try store.message(id: id), message.conversationId == scope.room, message.topicId == scope.topic,
                      message.deletedAt == nil, message.mask == nil else { throw CocoaError(.userCancelled) }
                return message
            }
            _ = try PulseTextDelivery.enqueueRich(store: store, viewer: viewer, conversationId: scope.room,
                kind: "poll", content: q, payload: ["question": q, "options": opts], replyTo: source,
                topicId: scope.topic, exactReply: source != nil)
            session.outbox?.reloadPending()
            session.flushOutbox()
            dismiss()
            onSent()
        } catch {
            busy = false
            session.toasts.show("Poll was not queued. " + RoomViewModel.describe(error))
        }
    }

}

/// Schedule surface - POST /api/conversations/{id}/scheduled; the live draft
/// rides in pre-filled (web: "Type the message first, then schedule it").
private struct MirrorScheduleBuilder: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    let draftText: String
    let onSent: () -> Void
    let captureDraft: () -> PulseDraftReceipt?
    let onScheduled: (String, PulseDraftReceipt?) -> Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @Environment(\.colorScheme) private var systemScheme
    @State private var content = ""
    @State private var when = Date().addingTimeInterval(3600)
    @State private var minimumDate = Date()
    @State private var busy = false
    @State private var request = UUID()
    @State private var attempted: PulseScheduledChip.Attempt?

    var body: some View {
        MirrorPanel(title: "Schedule a message") {
            VStack(alignment: .leading, spacing: 10) {
                MirrorPanelHint("MESSAGE")
                MirrorTrayField(placeholder: "Type the message first, then schedule it", text: $content)
                MirrorPanelHint("WHEN - 30 SECONDS TO 30 DAYS OUT")
                DatePicker("", selection: $when, in: minimumDate..., displayedComponents: [.date, .hourAndMinute])
                    .labelsHidden()
                    .accessibilityLabel("Scheduled date and time")
                MirrorTrayAction(label: "Schedule send", disabled: !valid || busy) { send() }
            }
        }
        .environment(\.colorScheme, botanicalTheme.seasonalAppearance != nil ? .dark : systemScheme)
        .tint(botanicalTheme.seasonalAppearance != nil ? PulseTheme.emberGlowTop : PulseTheme.accent)
        .disabled(busy)
        .onAppear { if content.isEmpty { content = draftText } }
        .onDisappear { request = UUID() }
    }

    private var valid: Bool {
        PulseScheduledChip.canSubmit(text: content, date: when, previous: attempted)
    }

    private func send() {
        guard !busy, valid else { return }
        let epoch = session.sessionGeneration, ticket = UUID()
        request = ticket; busy = true
        let iso = ISO8601DateFormatter().string(from: when)
        let body = content.trimmingCharacters(in: .whitespacesAndNewlines)
        let draftReceipt = captureDraft()
        attempted = PulseScheduledChip.Attempt(text: body, date: when)
        Task {
            defer { if session.sessionGeneration == epoch && request == ticket { busy = false } }
            do {
                // A task queued by the old sheet must never submit under a new account.
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                let item = try await session.scheduleMessage(conversationId: row.id, content: body, scheduledAtIso: iso)
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                onScheduled(body, draftReceipt)
                try await session.acknowledgeScheduledCreation(item)
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                dismiss()
                onSent()
                session.toasts.show("Scheduled - it sends on its own")
            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch, request == ticket else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }
}

/// Quick-phrase surface - GET/POST/DELETE /api/users/{id}/phrases; tapping
/// a row inserts the line into the live draft (web F-MS-29 parity).
private struct MirrorPhrasesBuilder: View {
    @ObservedObject var session: PulseSession
    let onInsert: (String) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var phrases: [WireQuickPhrase] = []
    @State private var text = ""
    @State private var busy = false
    @State private var loadError: String?
    @State private var ticket = UUID()

    @State private var loading = true

    var body: some View {
        MirrorPanel(title: "Quick phrases") {
            VStack(alignment: .leading, spacing: 8) {
                HStack(spacing: 8) {
                    MirrorTrayField(placeholder: "Add a phrase...", text: $text)
                    Button {
                        add()
                    } label: {
                        Image(systemName: "plus").font(.system(size: 15, weight: .bold))
                            .foregroundColor(MirrorArt.gapInk)
                            .frame(width: 44, height: 44)
                            .background(MirrorArt.accent)
                            .clipShape(Circle())
                    }
                    .buttonStyle(.plain)
                }
                MirrorPanelScroll {
                    if let loadError { Button("\(loadError) Retry") { Task { await reload() } } }
                    if loading && phrases.isEmpty { ProgressView() }
                    if phrases.isEmpty && !loading && loadError == nil {
                        MirrorPanelHint("No phrases yet - add your first line above")
                    }
                    ForEach(phrases, id: \.id) { phrase in
                        HStack(spacing: 8) {
                            Button {
                                dismiss()
                                onInsert(phrase.text)
                            } label: {
                                Text(phrase.text)
                                    .font(.system(size: 13, weight: .medium)).foregroundColor(MirrorArt.textSoft)
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(.horizontal, 10).padding(.vertical, 8)
                                    .background(Color.white.opacity(0.05))
                                    .overlay(RoundedRectangle(cornerRadius: 10).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                                    .clipShape(RoundedRectangle(cornerRadius: 10))
                            }
                            .buttonStyle(.plain)
                            Button {
                                delete(phrase)
                            } label: {
                                Image(systemName: "trash").font(.system(size: 12)).foregroundColor(MirrorArt.faint)
                                    .frame(width: 32, height: 32)
                            }
                            .buttonStyle(.plain)
                        }
                        .padding(.vertical, 2)
                    }
                }
            }
        }
        .disabled(busy)
        .task(id: session.sessionGeneration) {
            phrases = []; text = ""; busy = false
            await reload()
        }
        .onDisappear { ticket = UUID() }
    }

    private func reload() async {
        guard !busy else { return }
        let epoch = session.sessionGeneration, api = session.api, request = UUID()
        ticket = request; loading = true
        do {
            let rows = try await api.quickPhrases()
            guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
            phrases = rows; loadError = nil; loading = false
        } catch {
            guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
            loadError = "Could not refresh quick phrases."; loading = false
        }
    }

    private func add() {
        let payload = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !busy, !payload.isEmpty, payload.utf16.count <= 120, phrases.count < 12 else { return }
        let epoch = session.sessionGeneration, api = session.api, request = UUID()
        ticket = request; busy = true
        Task {
            defer { if session.sessionGeneration == epoch && ticket == request { busy = false } }
            do {
                let phrase = try await api.createQuickPhrase(text: payload)
                guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
                phrases.removeAll { $0.id == phrase.id }; phrases.append(phrase)
                if text.trimmingCharacters(in: .whitespacesAndNewlines) == payload { text = "" }
                loadError = nil; loading = false
                PulseHaptics.success()

            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }

    private func delete(_ phrase: WireQuickPhrase) {
        guard !busy else { return }
        let epoch = session.sessionGeneration, api = session.api, request = UUID()
        ticket = request; busy = true
        Task {
            defer { if session.sessionGeneration == epoch && ticket == request { busy = false } }
            do {
                try await api.deleteQuickPhrase(phrase.id)
                guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
                phrases.removeAll { $0.id == phrase.id }
                PulseHaptics.tap()

            } catch {
                guard !Task.isCancelled, session.sessionGeneration == epoch, ticket == request else { return }
                session.toasts.show(RoomViewModel.describe(error))
            }
        }
    }
}

/// Sticker surface - real kind:"sticker" sends with the {emoji, pack}
/// payload the web sticker picker rides (chat-room.tsx 3237).
private struct MirrorStickerBuilder: View {
    @ObservedObject var session: PulseSession
    let scope: ReviewedRoomMediaScope
    let onCreated: (WireChatMessage) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var didQueue = false

    private let packs: [(name: String, emoji: [String])] = [
        ("Classic", ["\u{1F600}", "\u{1F602}", "\u{1F979}", "\u{1F60D}", "\u{1F914}", "\u{1F60E}", "\u{1F973}", "\u{1F634}"]),
        ("Hands", ["\u{1F44D}", "\u{1F44E}", "\u{1F44F}", "\u{1F64F}", "\u{1F4AA}", "\u{1F91D}", "\u{1F44C}", "\u{1FAF6}"]),
        ("Creatures", ["\u{1F431}", "\u{1F436}", "\u{1F98A}", "\u{1F438}", "\u{1F984}", "\u{1F43C}", "\u{1F419}", "\u{1F98B}"]),
    ]

    var body: some View {
        MirrorPanel(title: "Stickers") {
            VStack(alignment: .leading, spacing: 8) {
                ForEach(packs, id: \.name) { pack in
                    MirrorPanelHint(pack.name.uppercased())
                    LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 8), count: 4), spacing: 8) {
                        ForEach(pack.emoji, id: \.self) { glyph in
                            Button { send(glyph, pack.name) } label: {
                                Text(glyph).font(.system(size: 30))
                                    .frame(maxWidth: .infinity).frame(height: 56)
                                    .background(Color.white.opacity(0.05))
                                    .overlay(RoundedRectangle(cornerRadius: 12).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                                    .clipShape(RoundedRectangle(cornerRadius: 12))
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.bottom, 6)
                }
            }
        }
    }

    private func send(_ emoji: String, _ pack: String) {
        guard !didQueue else { return }
        guard let viewer = session.viewer, let store = scope.currentStore(session, requireVisible: true) else {
            session.toasts.show("Local storage is not ready. Nothing was queued.")
            return
        }
        do {
            let source = try scope.reply.map { id -> WireChatMessage in
                guard let message = try store.message(id: id), message.conversationId == scope.room, message.topicId == scope.topic,
                      message.deletedAt == nil, message.mask == nil else { throw CocoaError(.userCancelled) }
                return message
            }
            let message = try PulseTextDelivery.enqueueRich(store: store, viewer: viewer, conversationId: scope.room,
                kind: "sticker", content: emoji, payload: ["emoji": emoji, "pack": pack], replyTo: source,
                topicId: scope.topic, exactReply: source != nil)
            didQueue = true
            onCreated(message)
            session.outbox?.reloadPending()
            session.flushOutbox()
            dismiss()
        } catch { session.toasts.show("Message was not queued. " + RoomViewModel.describe(error)) }
    }
}

/// Events surface - POST /api/conversations/{id}/events (title + when).
private struct MirrorEventsBuilder: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    let onSent: () -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var title = ""
    @State private var description = ""
    @State private var when = Date().addingTimeInterval(86400)
    @State private var busy = false
    @State private var submission: Task<Void, Never>?

    var body: some View {
        MirrorPanel(title: "New event") {
            VStack(alignment: .leading, spacing: 10) {
                MirrorPanelHint("TITLE")
                MirrorTrayField(placeholder: "What are we planning?", text: $title)
                MirrorPanelHint("WHEN")
                DatePicker("", selection: $when, in: Date()..., displayedComponents: [.date, .hourAndMinute])
                    .labelsHidden()
                MirrorPanelHint("DETAILS - OPTIONAL")
                MirrorTrayField(placeholder: "Add context...", text: $description)
                MirrorTrayAction(label: "Post event", disabled: title.trimmingCharacters(in: .whitespaces).isEmpty || busy) { send() }
            }
            .disabled(busy)
        }
        .onDisappear { submission?.cancel() }
        .onChange(of: session.sessionGeneration) { _, _ in submission?.cancel(); dismiss() }
    }

    private func send() {
        guard !busy, session.ready, session.viewer != nil else { return }
        let client = session.api, epoch = session.sessionGeneration
        busy = true
        let iso = ISO8601DateFormatter().string(from: when)
        let t = title.trimmingCharacters(in: .whitespaces)
        let d = description.trimmingCharacters(in: .whitespaces)
        submission = Task { @MainActor in
            defer { if session.sessionGeneration == epoch { busy = false } }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                _ = try await client.createEvent(
                    conversationId: row.id,
                    title: t,
                    startsAtIso: iso,
                    description: d.isEmpty ? nil : d,
                    location: nil
                )
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch else { return }
                dismiss()
                onSent()
                session.toasts.show("Event posted - RSVPs are live")
            } catch is CancellationError { }
            catch {
                if !Task.isCancelled, session.sessionGeneration == epoch {
                    session.toasts.show(RoomViewModel.describe(error))
                }
            }
        }
    }
}

/// Kanban surface - POST real card (web board columns todo/doing/done).
private struct MirrorKanbanBuilder: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    let onSent: () -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var title = ""
    @State private var column = "todo"
    @State private var busy = false
    @State private var roster: [WireKanbanAssignee] = []
    @State private var assignee: String?
    @State private var boardReady = false
    @State private var canEdit = false
    @State private var submission: Task<Void, Never>?

    private let columns: [(id: String, label: String)] = [
        ("todo", "Todo"), ("doing", "Doing"), ("done", "Done"),
    ]

    var body: some View {
        MirrorPanel(title: "Kanban card") {
            VStack(alignment: .leading, spacing: 10) {
                MirrorPanelHint("TASK")
                MirrorTrayField(placeholder: "What needs doing?", text: $title)
                MirrorPanelHint("COLUMN")
                HStack(spacing: 6) {
                    ForEach(columns, id: \.id) { col in
                        Button {
                            column = col.id
                        } label: {
                            Text(col.label)
                                .font(.system(size: 12, weight: .bold))
                                .foregroundColor(column == col.id ? MirrorArt.gapInk : MirrorArt.textSoft)
                                .frame(maxWidth: .infinity).frame(height: 34)
                                .background(column == col.id ? MirrorArt.accent : MirrorArt.glass7)
                                .clipShape(Capsule())
                        }
                        .buttonStyle(.plain)
                    }
                }
                if !roster.isEmpty {
                    Picker("Assigned to", selection: $assignee) {
                        Text("Unassigned").tag(nil as String?)
                        ForEach(roster) { person in Text(person.name).tag(Optional(person.id)) }
                    }
                }
                if !boardReady { Text("Loading task board…").font(.caption).foregroundStyle(.secondary) }
                else if !canEdit { Text("This board is read-only.").font(.caption).foregroundStyle(.secondary) }
                MirrorTrayAction(label: "Add card", disabled: !boardReady || !canEdit ||
                    title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || busy) { send() }
            }
        }
        .disabled(busy)
        .task(id: session.sessionGeneration) {
            let client = session.api, epoch = session.sessionGeneration
            guard let page = try? await client.kanbanBoard(conversationId: row.id),
                  !Task.isCancelled, session.sessionGeneration == epoch, session.api.baseURL == client.baseURL,
                  session.api.authToken == client.authToken else { return }
            roster = page.assignees ?? []
            canEdit = page.canEdit != false
            boardReady = true
        }
        .onDisappear { submission?.cancel() }
        .onChange(of: session.sessionGeneration) { _, _ in submission?.cancel(); dismiss() }
    }

    private func send() {
        guard !busy, boardReady, canEdit, session.ready, session.viewer != nil else { return }
        let client = session.api, epoch = session.sessionGeneration
        busy = true
        let t = title.trimmingCharacters(in: .whitespacesAndNewlines)
        let selectedColumn = column, selectedAssignee = assignee
        submission = Task { @MainActor in
            defer { if session.sessionGeneration == epoch { busy = false } }
            do {
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch, session.api.baseURL == client.baseURL,
                      session.api.authToken == client.authToken else { return }
                _ = try await client.createKanbanCard(
                    conversationId: row.id,
                    title: t,
                    column: selectedColumn,
                    assigneeId: selectedAssignee,
                    messageId: nil
                )
                try Task.checkCancellation()
                guard session.sessionGeneration == epoch, session.api.baseURL == client.baseURL,
                      session.api.authToken == client.authToken else { return }
                dismiss()
                onSent()
            } catch is CancellationError { }
            catch {
                if !Task.isCancelled, session.sessionGeneration == epoch { session.toasts.show(RoomViewModel.describe(error)) }
            }
        }
    }
}

/// Tournament surface - POST /api/tournaments (web group rule enforced at
/// the tile: the tile itself is disabled outside groups).
@MainActor
private struct MirrorTournamentBuilder: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    let onSent: () -> Void
    let onCreated: (WireChatMessage) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var name = ""
    @State private var error: String?
    @StateObject private var operations = PulseRoomOperations()

    var body: some View {
        MirrorPanel(title: "New tournament") {
            VStack(alignment: .leading, spacing: 10) {
                MirrorPanelHint("BRACKET NAME")
                MirrorTrayField(placeholder: "Friday night tictactoe...", text: $name)
                    .disabled(!operations.pending.isEmpty)
                if let error { Text(error).font(.caption).foregroundStyle(.red) }
                MirrorTrayAction(label: operations.pending.isEmpty ? "Start tournament" : "Confirming…", disabled: name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || !operations.pending.isEmpty) { send() }
            }
        }
        .onDisappear { operations.stop() }
        .onChange(of: session.sessionGeneration) { _ in operations.stop() }
    }

    private func send() {
        let n = name.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !n.isEmpty, n.utf16.count <= 40 else { error = "Use a name between 1 and 40 characters."; return }
        let api = session.api
        let generation = session.sessionGeneration
        error = nil
        operations.run(key: "create", operation: {
            do {
                let result = try await api.createTournament(conversationId: row.id, name: n)
                try Task.checkCancellation()
                guard generation == session.sessionGeneration, let message = result.message else { return false }
                onCreated(message)
                try await api.acknowledgeTournamentCreation(conversationId: row.id, name: n, receipt: result)
                try Task.checkCancellation()
                guard generation == session.sessionGeneration else { return false }
                session.toasts.show(result.replayed == true ? "Recovered the previous tournament" : "Tournament is live")
                return true
            } catch {
                if !Task.isCancelled, generation == session.sessionGeneration {
                    self.error = (error as? PulseAPIClient.Failure)?.message ?? "Season not confirmed. Retry the same name to recover it."
                }
                return false
            }
        }, onSuccess: { onSent(); dismiss() })
    }
}

/// Location surface - one-shot CoreLocation fix, then a real kind:"location"
/// send with the {lat, lng, label} payload (chat-room.tsx 3257).
private struct MirrorLocationBuilder: View {
    @ObservedObject var session: PulseSession
    let review: ReviewedRoomMediaScope
    let canShare: () -> Bool
    let onCreated: (WireChatMessage) -> Void
    @Environment(\.dismiss) private var dismiss
    @Environment(\.scenePhase) private var scene
    @StateObject private var locator = LocationFixModel()
    @State private var allowed = ChatLocationPrivacy.allowed
    @State private var busy = false

    private var reviewing: Bool { canShare() && review.currentStore(session, requireVisible: true) != nil }

    private func findPin() {
        guard reviewing, scene == .active, ChatLocationPrivacy.allowed else { locator.reset(); return }
        locator.requestFix()
    }

    var body: some View {
        MirrorPanel(title: "Share location") {
            VStack(alignment: .leading, spacing: 10) {
                if !reviewing {
                    MirrorPanelHint("The original chat changed. Close this sheet to review another pin.")
                } else if !allowed {
                    MirrorPanelHint("Location sharing is off. You can turn it on in Anuxeve Settings → Privacy.")
                } else {
                    switch locator.status {
                    case .idle:
                        MirrorPanelHint("Find an approximate position. Nothing is shared until you confirm.")
                        MirrorTrayAction(label: "Find approximate location") { findPin() }
                    case .locating:
                        ProgressView("Finding an approximate position…")
                    case .ready:
                        if let lat = locator.lat, let lng = locator.lng {
                            Text(String(format: "%.2f, %.2f", lat, lng))
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundColor(MirrorArt.textSoft)
                        }
                        MirrorPanelHint("This approximate pin goes only to the originally selected chat.")
                        Button("Refresh location") { findPin() }
                        MirrorTrayAction(label: "Send map pin", disabled: busy) { send() }
                    case .denied:
                        MirrorPanelHint("iPhone location permission is off. Check Anuxeve’s permissions in iPhone Settings.")
                        MirrorTrayAction(label: "Try again") { findPin() }
                    case .failed:
                        MirrorPanelHint("Couldn’t find a recent position. Make sure iPhone Location Services are on.")
                        MirrorTrayAction(label: "Try again") { findPin() }
                    }
                }
            }
        }
        .onDisappear { locator.reset() }
        .onChange(of: reviewing) { _, current in if !current { locator.reset() } }
        .onChange(of: scene) { _, next in if next == .background { locator.reset() } }
        .onReceive(NotificationCenter.default.publisher(for: ChatLocationPrivacy.changed)) { _ in
            allowed = ChatLocationPrivacy.allowed
            if !allowed { locator.reset() }
        }
    }

    private func send() {
        guard !busy, scene == .active, reviewing else { return }
        guard let (lat, lng) = locator.reviewedPin() else { locator.reset(); return }
        busy = true
        guard let viewer = session.viewer, let store = review.currentStore(session, requireVisible: true) else {
            busy = false
            session.toasts.show("Local storage is not ready. Nothing was queued.")
            return
        }
        do {
            let message = try PulseTextDelivery.enqueueReviewedRoomPin(store: store, viewer: viewer, review: review,
                latitude: lat, longitude: lng, label: "Approximate location")
            locator.reset()
            onCreated(message)
            session.outbox?.reloadPending()
            session.flushOutbox()
            dismiss()
        } catch {
            busy = false
            session.toasts.show("Message was not queued. " + RoomViewModel.describe(error))
        }
    }
}

// MARK: R103 - Whiteboard surface (whiteboard-sheet.tsx 643-849 truth)

/// The web whiteboard drawer on the mirror chassis: amber icon chip +
/// status-dot header, dot-grid canvas (web 22px radial grid at
/// rgba(255,255,255,0.09)), the web stroke palette and widths
/// (2/5/10), Undo and the two-tap Clear (2.6s auto-reset, rose
/// confirm). The domain session (PulseWhiteboardSession) owns sync,
/// durable drafts, command acks and the poll loop - this view only
/// draws and gestures.
private struct MirrorWhiteboardBoardView: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    @Environment(\.dismiss) private var dismiss
    @StateObject private var board: PulseWhiteboardSession
    // Web STROKE_COLORS (whiteboard-sheet.tsx:60) - 'emerald' is the ember
    // #c9762b exactly like the web's own palette entry.
    private let colors: [(String, String)] = [
        ("#c9762b", "Emerald"), ("#f43f5e", "Rose"), ("#f59e0b", "Amber"),
        ("#8b5cf6", "Violet"), ("#06b6d4", "Cyan"), ("#f4f4f5", "Chalk white"),
    ]
    private let widths: [Double] = [2, 5, 10] // web STROKE_WIDTHS
    @State private var color = "#c9762b"
    @State private var width = 5.0
    @Environment(\.scenePhase) private var scenePhase
    @State private var clearReview: PulseWhiteboardSession.ClearReview?
    private var confirmClear: Bool { clearReview != nil }
    @State private var live: [[Double]] = []

    init(session: PulseSession, row: MirrorViewModel.MirrorRow) {
        self.session = session
        self.row = row
        _board = StateObject(wrappedValue: PulseWhiteboardSession.signed(room: row.id, session: session))
    }

    private var strokeCount: Int { board.remote.count + board.pending.count + (live.isEmpty ? 0 : 1) }

    /// Web status line (whiteboard-sheet.tsx:629-633).
    private var statusLine: String {
        if board.error != nil { return "Reconnecting\u{2026}" }
        if !board.ready { return "Syncing\u{2026}" }
        return "\(strokeCount) \(strokeCount == 1 ? "stroke" : "strokes") \u{00b7} live"
    }

    var body: some View {
        // R104 - self-chromed like every sibling builder: one panel, one X.
        MirrorPanel(title: "Whiteboard") {
        VStack(alignment: .leading, spacing: 0) {
            // status dot row (web 663-671): rose offline, amber otherwise
            HStack(spacing: 6) {
                Circle()
                    .fill(board.error != nil ? MirrorArt.red : MirrorArt.controlAccent)
                    .frame(width: 6, height: 6)
                Text(statusLine).font(.system(size: 11, weight: .medium)).foregroundColor(MirrorArt.dim)
                Spacer(minLength: 0)
                if let error = board.error, !error.isEmpty {
                    Text(error).font(.system(size: 10, weight: .medium)).foregroundColor(MirrorArt.faint)
                        .lineLimit(1).frame(maxWidth: 160, alignment: .trailing)
                }
            }
            .padding(.bottom, 10)
            // canvas (web 688-728): dot-grid backdrop + normalized strokes
            GeometryReader { geo in
                let canvasSize = geo.size
                ZStack {
                    MirrorWhiteboardCanvas(
                        remote: board.remote,
                        pending: board.ready ? board.pending : [],
                        live: live,
                        liveColor: color,
                        liveWidth: width
                    )
                    if strokeCount == 0 {
                        // web 710-722 empty hint
                        VStack(spacing: 10) {
                            Image(systemName: "pencil.line")
                                .font(.system(size: 20))
                                .foregroundColor(MirrorArt.controlAccent)
                                .frame(width: 44, height: 44)
                                .background(MirrorArt.controlField)
                                .clipShape(RoundedRectangle(cornerRadius: 14))
                            Text("The board is empty - draw something, everyone in this chat sees it live.")
                                .font(.system(size: 12.5, weight: .medium))
                                .foregroundColor(MirrorArt.faint)
                                .multilineTextAlignment(.center)
                                .frame(maxWidth: 240)
                        }
                        .allowsHitTesting(false)
                    }
                    if !board.ready {
                        Text(board.error == nil ? "Loading the board\u{2026}" : "Offline - strokes you draw are saved locally")
                            .font(.system(size: 12, weight: .medium)).foregroundColor(MirrorArt.faint)
                            .padding(.horizontal, 12).padding(.vertical, 6)
                            .background(MirrorArt.bg)
                            .clipShape(Capsule())
                            .allowsHitTesting(false)
                    }
                }
                .gesture(
                    DragGesture(minimumDistance: 0)
                        .onChanged { value in
                            guard board.ready, !board.busy, board.canDraw else { return }
                            let nx = Double(min(max(value.location.x, 0), canvasSize.width)) / Double(max(canvasSize.width, 1))
                            let ny = Double(min(max(value.location.y, 0), canvasSize.height)) / Double(max(canvasSize.height, 1))
                            guard live.count < 500 else { return } // web POINTS_MAX_PER_STROKE
                            if let last = live.last,
                               abs(last[0] - nx) < 0.002, abs(last[1] - ny) < 0.002 { return }
                            live.append([nx, ny])
                        }
                        .onEnded { _ in
                            guard board.ready, !board.busy, board.canDraw else { live = []; return }
                            board.draw(color: color, width: width, points: live)
                            live = []
                        }
                )
            }
            .frame(maxWidth: .infinity)
            .frame(minHeight: 220, idealHeight: 340, maxHeight: 420)
            .clipShape(RoundedRectangle(cornerRadius: 16))
            .background(MirrorArt.bg)
            .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.controlRim, lineWidth: 1))
            // toolbar (web 731-818)
            VStack(spacing: 10) {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 6) {
                        // color radiogroup (web 735-756)
                        ForEach(colors, id: \.0) { entry in
                            Button {
                                color = entry.0
                            } label: {
                                Circle().fill(Color(hex: entry.0))
                                    .frame(width: 20, height: 20)
                                    .padding(5)
                                    .overlay(Circle().strokeBorder(color == entry.0 ? MirrorArt.controlAccent : Color.clear, lineWidth: 2))
                                    .frame(width: 44, height: 44)
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel(entry.1)
                            .accessibilityAddTraits(color == entry.0 ? .isSelected : [])
                        }
                        Rectangle().fill(MirrorArt.controlRim).frame(width: 1, height: 28)
                        // width radiogroup (web 760-781): dots sized by width
                        ForEach(widths, id: \.self) { w in
                            Button {
                                width = w
                            } label: {
                                Circle().fill(MirrorArt.text)
                                    .frame(width: CGFloat(w) * 1.2 + 2, height: CGFloat(w) * 1.2 + 2)
                                    .frame(width: 44, height: 44)
                                    .background(width == w ? MirrorArt.controlAccent.opacity(0.16) : Color.clear)
                                    .clipShape(Circle())
                            }
                            .buttonStyle(.plain)
                            .accessibilityLabel("Stroke width \(Int(w))")
                            .accessibilityAddTraits(width == w ? .isSelected : [])
                        }
                    }
                }
                HStack(spacing: 8) {
                    // Undo (web 793-799)
                    Button {
                        PulseHaptics.tap()
                        board.undoMine()
                    } label: {
                        HStack(spacing: 6) {
                            Image(systemName: "arrow.uturn.backward").font(.system(size: 13, weight: .bold))
                            Text("Undo").font(.system(size: 13, weight: .bold))
                        }
                        .foregroundColor(MirrorArt.text)
                        .frame(maxWidth: .infinity).frame(height: 44)
                        .background(MirrorArt.controlField)
                        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.controlRim, lineWidth: 1))
                        .clipShape(RoundedRectangle(cornerRadius: 16))
                    }
                    .buttonStyle(.plain)
                    .disabled(!board.ready || board.busy || !board.canDraw || !board.pending.isEmpty)
                    .opacity(!board.ready || board.busy || !board.canDraw || !board.pending.isEmpty ? 0.4 : 1)
                    .accessibilityLabel("Undo my last stroke")
                    // Clear (web 801-813): two-tap confirm, rose while armed
                    Button {
                        PulseHaptics.tap()
                        if let review = clearReview {
                            clearReview = nil
                            board.clearBoard(review)
                        } else {
                            clearReview = board.clearReview
                        }
                    } label: {
                        HStack(spacing: 6) {
                            Image(systemName: "eraser").font(.system(size: 13, weight: .bold))
                            Text(confirmClear ? "Tap again" : "Clear board").font(.system(size: 13, weight: .bold))
                        }
                        .foregroundColor(confirmClear ? .white : MirrorArt.red)
                        .frame(maxWidth: .infinity).frame(height: 44)
                        .background(confirmClear ? MirrorArt.red : MirrorArt.controlField)
                        .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(confirmClear ? Color.clear : MirrorArt.controlRim, lineWidth: 1))
                        .clipShape(RoundedRectangle(cornerRadius: 16))
                    }
                    .buttonStyle(.plain)
                    .disabled(!board.ready || board.busy || !board.canClear)
                    .opacity(!board.ready || board.busy || !board.canClear ? 0.4 : 1)
                    .accessibilityLabel(confirmClear ? "Tap again to clear the whole board" : "Clear board for everyone")
                }
            }
            .padding(.top, 12)
        }
        .task(id: scenePhase) {
            if scenePhase == .active { await board.run() } else { board.stop(); clearReview = nil }
        }
        .onDisappear { board.stop() }
        .onChange(of: session.sessionGeneration) { _, _ in board.stop(); dismiss() }
        // web 596: the 2.6s confirm auto-reset
        .task(id: confirmClear) {
            guard confirmClear else { return }
            do { try await Task.sleep(nanoseconds: 2_600_000_000) } catch { return }
            clearReview = nil
        }
        }
    }
}

/// One shared Canvas: dot-grid backdrop (web 693-694: 22px radial grid)
/// plus remote + pending + live strokes, all normalized 0..1.
private struct MirrorWhiteboardCanvas: View {
    let remote: [WireWhiteboardStroke]
    let pending: [WireWhiteboardStrokePost]
    let live: [[Double]]
    let liveColor: String
    let liveWidth: Double

    var body: some View {
        Canvas { context, size in
            // dot grid (web 693-694)
            let dotColor = Color.white.opacity(0.09)
            var x: CGFloat = 11
            while x < size.width {
                var y: CGFloat = 11
                while y < size.height {
                    context.fill(Path(ellipseIn: CGRect(x: x, y: y, width: 1.2, height: 1.2)), with: .color(dotColor))
                    y += 22
                }
                x += 22
            }
            func draw(_ points: [[Double]]?, color: String?, width: Double?) {
                guard let points, points.count >= 2 else { return }
                var path = Path()
                guard let first = points.first else { return }
                path.move(to: CGPoint(x: first[0] * size.width, y: first[1] * size.height))
                for pair in points.dropFirst() {
                    path.addLine(to: CGPoint(x: pair[0] * size.width, y: pair[1] * size.height))
                }
                context.stroke(path, with: .color(Color(hex: color ?? "#c9762b")),
                    style: StrokeStyle(lineWidth: CGFloat(width ?? 3), lineCap: .round, lineJoin: .round))
            }
            for stroke in remote {
                draw(stroke.points, color: stroke.color, width: stroke.width)
            }
            for stroke in pending {
                draw(stroke.points, color: stroke.color, width: stroke.width)
            }
            draw(live, color: liveColor, width: liveWidth)
        }
        .allowsHitTesting(false)
    }
}

// MARK: R103 - Red packet composer (redpacket-sheet.tsx truth)

/// The web composer on the mirror chassis: total (1..10,000 PC) with a
/// whole-number validation, a 1..50 grab stepper, a 60-char festive
/// note, the live split preview + wallet balance, and the amber→rose
/// submit. Sends through the journal-backed createRedPacket (durable
/// replay identity - a lost-ACK retry recovers the same packet), then
/// appends the server carrier instantly (web pulse:external-message).
private struct MirrorRedPacketComposerView: View {
    @ObservedObject var session: PulseSession
    let row: MirrorViewModel.MirrorRow
    let onCreated: (WireChatMessage) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var amountRaw = ""
    @State private var count = 1
    @State private var note = ""
    @State private var busy = false
    @State private var coins: Int?
    @State private var walletEpoch = UUID()

    // server-side bounds (redpacket-sheet.tsx:50-58)
    private let totalMin = 1, totalMax = 10_000
    private let countMin = 1, countMax = 50
    private let noteMax = 60

    private var total: Int? {
        let value = Int(amountRaw.trimmingCharacters(in: .whitespaces))
        guard let value else { return nil }
        return value
    }
    private var totalValid: Bool {
        guard let total else { return false }
        return total >= totalMin && total <= totalMax
    }
    private var countFitsTotal: Bool { totalValid && total! >= count }
    private var affordable: Bool { coins == nil || (totalValid && total! <= coins!) }
    private var valid: Bool { totalValid && countFitsTotal && affordable }
    private var avg: Int { totalValid && countFitsTotal ? total! / count : 0 }

    /// The three rose hints, priority exactly like the web (amount > fit > balance).
    private var hint: String? {
        if !amountRaw.isEmpty && !totalValid { return "Enter a whole number between \(totalMin) and \(totalMax) PC." }
        if totalValid && !countFitsTotal { return "Total must be at least \(count) PC so every grab wins 1 PC." }
        if totalValid && countFitsTotal && !affordable { return "Insufficient PC - your balance is \(coins ?? 0)." }
        return nil
    }

    var body: some View {
        MirrorPanel(title: "Red packet") {
            VStack(alignment: .leading, spacing: 12) {
                MirrorPanelHint("RANDOM SPLIT · EVERY GRAB WINS AT LEAST 1 PC")
                // amount (web 178-219)
                MirrorPanelHint("TOTAL (PC)")
                HStack(spacing: 8) {
                    TextField("30", text: $amountRaw)
                        .keyboardType(.numberPad)
                        .font(.system(size: 16, weight: .bold)).foregroundColor(MirrorArt.text)
                    Text("PC").font(.system(size: 12, weight: .bold)).foregroundColor(MirrorArt.dim)
                }
                .padding(.horizontal, 14).frame(height: 48)
                .background(MirrorArt.glass7)
                .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                .clipShape(RoundedRectangle(cornerRadius: 14))
                if let hint {
                    Text(hint).font(.system(size: 11.5, weight: .medium)).foregroundColor(MirrorArt.red)
                }
                // count stepper (web 222-272)
                MirrorPanelHint("GRABS")
                HStack(spacing: 8) {
                    Button {
                        PulseHaptics.tap()
                        if count > countMin { count -= 1 }
                    } label: {
                        Image(systemName: "minus").font(.system(size: 14, weight: .bold))
                            .foregroundColor(MirrorArt.textSoft)
                            .frame(width: 44, height: 44)
                            .background(Color.white.opacity(0.05))
                            .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                            .clipShape(RoundedRectangle(cornerRadius: 14))
                    }
                    .buttonStyle(.plain)
                    .disabled(count <= countMin)
                    .opacity(count <= countMin ? 0.4 : 1)
                    .accessibilityLabel("Decrease grab count")
                    Text("\(count)")
                        .font(.system(size: 15, weight: .bold)).foregroundColor(MirrorArt.text)
                        .frame(maxWidth: .infinity).frame(height: 44)
                        .background(MirrorArt.glass7)
                        .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                        .clipShape(RoundedRectangle(cornerRadius: 14))
                        .accessibilityLabel("Number of grabs")
                    Button {
                        PulseHaptics.tap()
                        if count < countMax { count += 1 }
                    } label: {
                        Image(systemName: "plus").font(.system(size: 14, weight: .bold))
                            .foregroundColor(MirrorArt.textSoft)
                            .frame(width: 44, height: 44)
                            .background(Color.white.opacity(0.05))
                            .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                            .clipShape(RoundedRectangle(cornerRadius: 14))
                    }
                    .buttonStyle(.plain)
                    .disabled(count >= countMax)
                    .opacity(count >= countMax ? 0.4 : 1)
                    .accessibilityLabel("Increase grab count")
                }
                // note (web 275-296)
                MirrorPanelHint("NOTE · \(note.count)/\(noteMax)")
                MirrorTrayField(placeholder: "Lucky money, on me!", text: $note)
                    .onChange(of: note) { value in
                        if value.count > noteMax { note = String(value.prefix(noteMax)) }
                    }
                // live preview + balance (web 299-316)
                VStack(alignment: .leading, spacing: 4) {
                    HStack(spacing: 4) {
                        Text(totalValid ? "\(total!) PC" : "- PC")
                            .font(.system(size: 12.5, weight: .semibold)).foregroundColor(MirrorArt.text)
                        Text("· \(count) grab\(count == 1 ? "" : "s")\(totalValid && countFitsTotal ? " · ≈ \(avg) PC each" : "")")
                            .font(.system(size: 12.5, weight: .medium)).foregroundColor(MirrorArt.dim)
                    }
                    if let coins {
                        HStack(spacing: 6) {
                            Image(systemName: "wallet.pass").font(.system(size: 12))
                            Text("Balance \(coins) PC")
                                .font(.system(size: 11.5, weight: .medium))
                        }
                        .foregroundColor(affordable ? MirrorArt.dim : MirrorArt.red)
                    }
                }
                .padding(.horizontal, 14).padding(.vertical, 10)
                .background(Color.white.opacity(0.05))
                .overlay(RoundedRectangle(cornerRadius: 14).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                .clipShape(RoundedRectangle(cornerRadius: 14))
                // submit (web 319-331): amber→rose gradient like the web
                Button {
                    send()
                } label: {
                    HStack(spacing: 8) {
                        if busy { ProgressView().tint(.white) }
                        Text(busy ? "Sending…" : (totalValid ? "Send \(total!) PC" : "Send red packet"))
                            .font(.system(size: 15, weight: .bold))
                    }
                    .foregroundColor(.white)
                    .frame(maxWidth: .infinity).frame(height: 48)
                    .background(
                        Group {
                            if valid && !busy {
                                LinearGradient(colors: [MirrorTrayTone.amber, Color(red: 0xFB/255.0, green: 0x71/255.0, blue: 0x85/255.0)],
                                    startPoint: .leading, endPoint: .trailing)
                            } else {
                                Color(red: 0x3F/255.0, green: 0x3F/255.0, blue: 0x46/255.0)
                            }
                        }
                    )
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                }
                .buttonStyle(.plain)
                .disabled(!valid || busy)
                .opacity(!valid && !busy ? 0.6 : 1)
                .accessibilityLabel("Send red packet")
            }
        }
        .task(id: walletEpoch) {
            // web: real balance for the affordability hint (staleTime 10s)
            let epoch = session.sessionGeneration
            if let wallet = try? await session.api.wallet(),
               session.sessionGeneration == epoch {
                coins = wallet.coins
            }
        }
    }

    private func send() {
        guard valid, !busy, let total else { return }
        guard session.viewer != nil else {
            session.toasts.show("The account store is not ready. Nothing was sent.")
            return
        }
        let epoch = session.sessionGeneration
        busy = true
        Task {
            defer { if session.sessionGeneration == epoch { busy = false } }
            do {
                guard !Task.isCancelled, session.sessionGeneration == epoch else { return }
                let result = try await session.api.createRedPacket(
                    conversationId: row.id, total: total, count: count,
                    note: note.isEmpty ? nil : String(note.prefix(noteMax)))
                guard session.sessionGeneration == epoch else { return }
                if let message = result.message { onCreated(message) }
                session.toasts.show(result.replayed == true ? "Recovered the previous red packet" : "Red packet sent")
                PulseHaptics.success()
                dismiss()
            } catch {
                guard session.sessionGeneration == epoch else { return }
                session.toasts.show((error as? PulseAPIClient.Failure)?.message ?? "Could not send the red packet.")
            }
        }
    }
}

// MARK: R103 - Red packet bubble (redpacket-bubble.tsx truth)

/// The web gradient card, 1:1: amber→rose rounded-3xl, the 48pt face
/// that flips from envelope to the revealed +N after a grab, the web's
/// exact status-line semantics (mine > grabbed > state), and the
/// expanded grabs ledger with the Lucky crown on the max grab.
/// Self-fetching on the real detail endpoint (20s poll like the web).
private struct MirrorRedPacketBubble: View {
    let packet: WireRedPacketPayload
    let mine: Bool
    let senderName: String
    let viewerId: String
    let api: PulseAPIClient
    let onToast: (String) -> Void

    @State private var detail: WireRedPacketDetail?
    @State private var failed = false
    @State private var grabbing = false
    @State private var expanded = false

    private var note: String {
        let trimmed = packet.note?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        return trimmed.isEmpty ? "A little luck for you" : trimmed
    }
    private var isMine: Bool { mine || (detail?.isMine ?? false) }
    private var myGrab: Int? { detail?.myGrab }
    private var status: String? { detail?.packet?.status }

    /// Status line exactly per the web QA contract (mine > grabbed > state).
    private var statusLine: String {
        if isMine, let packet = detail?.packet {
            return "\(packet.grabbed ?? 0) of \(packet.count ?? 0) grabbed - tap for details"
        }
        if let myGrab { return "+\(myGrab) PC" }
        guard let status else { return "…" }
        if status == "open" { return "Tap to open" }
        if status == "exhausted" { return "All grabbed" }
        return "Expired"
    }

    private var openable: Bool {
        detail != nil && status == "open" && !isMine && myGrab == nil
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            if failed {
                // web 138-148 error card
                HStack(spacing: 12) {
                    Image(systemName: "gift").font(.system(size: 22)).foregroundColor(MirrorArt.faint)
                    Text("Red packet unavailable")
                        .font(.system(size: 12.5, weight: .medium)).foregroundColor(MirrorArt.dim)
                    Spacer(minLength: 0)
                }
                .padding(14)
                .frame(width: 224)
                .background(MirrorArt.glass7)
                .overlay(RoundedRectangle(cornerRadius: 24).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                .clipShape(RoundedRectangle(cornerRadius: 24))
            } else {
                Button {
                    if openable { grab() } else { PulseHaptics.tap(); expanded.toggle() }
                } label: {
                    HStack(spacing: 12) {
                        // face (web 168-209): envelope ↔ revealed +N
                        ZStack {
                            if let myGrab {
                                Text("+\(myGrab)")
                                    .font(.system(size: 15, weight: .heavy)).foregroundColor(.white)
                                    .transition(.scale(scale: 0.7).combined(with: .opacity))
                            } else if grabbing || detail == nil {
                                ProgressView().tint(.white)
                            } else {
                                Image(systemName: "gift.fill").font(.system(size: 26)).foregroundColor(.white)
                            }
                        }
                        .frame(width: 48, height: 48)
                        .background(Color.white.opacity(0.2))
                        .clipShape(RoundedRectangle(cornerRadius: 14))
                        VStack(alignment: .leading, spacing: 2) {
                            Text(note)
                                .font(.system(size: 14, weight: .bold)).foregroundColor(.white)
                                .lineLimit(1)
                            Text(statusLine)
                                .font(.system(size: 12, weight: .semibold))
                                .foregroundColor(.white.opacity(0.9)).lineLimit(1)
                            Text(isMine ? "From you" : "From \(senderName.isEmpty ? "the room" : senderName)")
                                .font(.system(size: 11, weight: .medium))
                                .foregroundColor(.white.opacity(0.7)).lineLimit(1)
                        }
                    }
                    .padding(14)
                    .frame(width: 224, alignment: .leading)
                    .background(LinearGradient(colors: [MirrorTrayTone.amber, Color(red: 0xF4/255.0, green: 0x3F/255.0, blue: 0x5E/255.0)],
                        startPoint: .topLeading, endPoint: .bottomTrailing))
                    .overlay(RoundedRectangle(cornerRadius: 24).strokeBorder(Color.white.opacity(0.25), lineWidth: 1))
                    .clipShape(RoundedRectangle(cornerRadius: 24))
                }
                .buttonStyle(.plain)
                .disabled(grabbing)
                .accessibilityLabel(openable ? "Grab red packet" : "Red packet")
                if expanded, let detail {
                    // grabs ledger (web 222-259): max-h-40 scroll + totals footer
                    VStack(spacing: 0) {
                        ScrollView {
                            VStack(spacing: 0) {
                                if (detail.grabs ?? []).isEmpty {
                                    HStack(spacing: 8) {
                                        Image(systemName: "person.2").font(.system(size: 13)).foregroundColor(MirrorArt.faint)
                                        Text("No grabs yet").font(.system(size: 12, weight: .medium)).foregroundColor(MirrorArt.faint)
                                    }
                                    .frame(maxWidth: .infinity, alignment: .leading)
                                    .padding(.horizontal, 10).padding(.vertical, 8)
                                } else {
                                    let grabs = detail.grabs ?? []
                                    let maxAmount = grabs.compactMap(\.amount).max() ?? 0
                                    ForEach(Array(grabs.enumerated()), id: \.element.userId) { _, grab in
                                        HStack(spacing: 10) {
                                            Text(String((grab.name ?? "P").prefix(1)).uppercased())
                                                .font(.system(size: 11, weight: .bold)).foregroundColor(MirrorArt.dim)
                                                .frame(width: 28, height: 28)
                                                .background(Color.white.opacity(0.12))
                                                .clipShape(Circle())
                                            Text((grab.name ?? "Player") + (grab.userId == viewerId ? " · you" : ""))
                                                .font(.system(size: 12.5, weight: .semibold)).foregroundColor(MirrorArt.textSoft)
                                                .lineLimit(1)
                                            if grabs.count > 1, grab.amount == maxAmount, let amount = grab.amount, amount > 0 {
                                                HStack(spacing: 2) {
                                                    Image(systemName: "crown.fill").font(.system(size: 9))
                                                    Text("Lucky").font(.system(size: 10, weight: .bold))
                                                }
                                                .foregroundColor(MirrorTrayTone.amber)
                                                .padding(.horizontal, 6).padding(.vertical, 2)
                                                .background(MirrorTrayTone.amber.opacity(0.15))
                                                .clipShape(Capsule())
                                            }
                                            Spacer(minLength: 0)
                                            Text("+\(grab.amount ?? 0)")
                                                .font(.system(size: 12.5, weight: .bold))
                                                .foregroundColor(MirrorTrayTone.amber)
                                        }
                                        .padding(.horizontal, 10).padding(.vertical, 6)
                                    }
                                }
                            }
                        }
                        .frame(maxHeight: 160)
                        Text("Total \(detail.packet?.total ?? 0) PC · \(detail.packet?.grabbed ?? 0)/\(detail.packet?.count ?? 0) grabbed")
                            .font(.system(size: 11, weight: .medium)).foregroundColor(MirrorArt.dim)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.horizontal, 12).padding(.vertical, 6)
                            .overlay(Rectangle().fill(MirrorArt.hairline).frame(height: 1), alignment: .top)
                    }
                    .frame(width: 224)
                    .background(MirrorArt.panel)
                    .overlay(RoundedRectangle(cornerRadius: 16).strokeBorder(MirrorArt.hairline, lineWidth: 1))
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                    .transition(.opacity.combined(with: .move(edge: .top)))
                }
            }
        }
        .animation(.easeInOut(duration: 0.2), value: expanded)
        .animation(.spring(response: 0.35, dampingFraction: 0.7), value: myGrab)
        .task {
            // web refetchInterval 20s + staleTime 5s - one loop keeps the
            // open→exhausted→expired transitions live.
            while !Task.isCancelled {
                do {
                    detail = try await api.redPacketDetail(packet.packetId)
                    failed = false
                } catch {
                    // a stale detail stays rendered; only a cold first read
                    // shows the web's unavailable card
                    if detail == nil { failed = true }
                }
                try? await Task.sleep(nanoseconds: 20_000_000_000)
            }
        }
    }

    private func grab() {
        guard !grabbing else { return }
        grabbing = true
        Task {
            defer { grabbing = false }
            do {
                let result = try await api.grabRedPacket(packet.packetId)
                // instant local patch (web qc.setQueryData), the next poll re-syncs
                if let current = detail, let stub = current.packet {
                    detail = WireRedPacketDetail(
                        packet: WireRedPacketStub(
                            id: stub.id, total: stub.total, count: stub.count,
                            grabbed: result.grabbed ?? stub.grabbed, note: stub.note,
                            expiresAt: stub.expiresAt, status: stub.status, senderId: stub.senderId),
                        senderName: current.senderName, grabs: current.grabs,
                        myGrab: result.amount, isMine: current.isMine)
                } else {
                    detail = WireRedPacketDetail(packet: nil, senderName: senderName, grabs: [], myGrab: result.amount, isMine: false)
                }
                PulseHaptics.success()
            } catch {
                onToast((error as? PulseAPIClient.Failure)?.message ?? "Could not grab the red packet.")
            }
        }
    }
}


/// Successive summaries replace the assertion; the mark also disappears at
/// its expiry while the device is offline or the room is already open.
struct PulseVerifiedMark: View {
    let badge: WireVerificationBadge?
    var body: some View {
        if let badge, let end = PulseFormat.date(badge.validUntil), end > Date() {
            TimelineView(.explicit([Date(), end])) { context in
                if context.date < end {
                    switch badge.kind {
                    case "premium": mark("diamond.fill", .purple, "Premium verified")
                    case "community": mark("star.fill", .yellow, "Community verified")
                    case "standard": mark("checkmark.seal.fill", .blue, "Identity verified")
                    default: EmptyView()
                    }
                }
            }
        }
    }
    private func mark(_ glyph: String, _ tint: Color, _ label: String) -> some View {
        Image(systemName: glyph)
            .font(.system(size: 11, weight: .semibold))
            .foregroundStyle(tint)
            .accessibilityLabel(label)
            .fixedSize()
    }
}


/// Mirror uses the same personal journal and reviewed shared control as standard chat.
private struct MirrorScreenSecurityEditor: View {
    let room: String
    @ObservedObject var settings: PulsePrefs
    @ObservedObject var session: PulseSession
    let onChanged: () -> Void
    @State private var detail: WireConversationSummary?
    @State private var error: String?
    @State private var work: Task<Void, Never>?
    @State private var ticket = UUID()

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Toggle(isOn: Binding(get: { settings.screenPrivacy[room] ?? true }, set: {
                settings.setScreenPrivacy(conversationId: room, on: $0)
            })) {
                Label("Screen security for you", systemImage: "eye.slash")
            }
            ScreenPrivacySyncNotice(prefs: settings, room: room)
            if let detail, detail.isSelf != true &&
               (!room.hasPrefix("g_") || detail.members.contains(where: { $0.id == session.viewer?.id && $0.role == "admin" })),
               let reviewed = detail.screenPrivacy {
                Toggle(isOn: Binding(get: { self.detail?.screenPrivacy ?? reviewed }, set: { choose($0, reviewed: reviewed) })) {
                    Label("Screen security for everyone", systemImage: "shield.lefthalf.filled")
                }.disabled(work != nil)
            }
            if let error {
                Text(error).font(.footnote).foregroundStyle(.secondary)
                Button("Refresh screen security") { choose(nil, reviewed: nil) }.disabled(work != nil)
            }
        }
        .padding(.vertical, 8)
        .task(id: "\(session.sessionGeneration):\(room):\(session.isForeground)") {
            stop()
            guard session.isForeground else { return }
            choose(nil, reviewed: nil)
        }
        .onDisappear(perform: stop)
    }

    private func stop() {
        ticket = UUID(); work?.cancel(); work = nil; detail = nil
    }

    private func choose(_ wanted: Bool?, reviewed: Bool?) {
        guard work == nil, let owner = session.viewer?.id else { return }
        let client = session.api, generation = session.sessionGeneration, store = session.store
        guard session.isForeground, session.ownsSignedRoomRead(client, generation: generation, store: store) else { return }
        let request = UUID()
        ticket = request
        error = nil
        work = Task { @MainActor in
            defer { if ticket == request { work = nil } }
            do {
                let privacyRead = settings.screenPrivacyRead(conversationId: room)
                let next: WireConversationSummary
                if let wanted, let reviewed {
                    next = try await client.setReviewedRoomScreenPrivacy(room, expected: reviewed, on: wanted)
                } else {
                    next = try await client.conversationDetail(id: room, userId: owner)
                }
                guard !Task.isCancelled, request == ticket, session.isForeground,
                      session.ownsSignedRoomRead(client, generation: generation, store: store) else { return }
                detail = next
                if let privacyRead, let personal = next.myScreenPrivacy {
                    settings.adoptServerScreenPrivacy(privacyRead, on: personal)
                }
                if wanted != nil { onChanged() }
            } catch {
                guard !Task.isCancelled, request == ticket,
                      session.ownsSignedRoomRead(client, generation: generation, store: store) else { return }
                detail = nil
                if wanted != nil { onChanged() }
                self.error = "Screen security wasn't confirmed. Refresh before trying again."
            }
        }
    }
}

/// Participant-controlled timer for the same native service used by standard
/// chat. A failed or interrupted change never restores a stale picker.
struct NativeDisappearingTimer: View {
    let room: String
    @ObservedObject var session: PulseSession
    var showsTitle = true
    var reviewBeforeSaving = false
    let onChanged: () -> Void
    @State private var detail: WireConversationSummary?
    @State private var loadError: String?
    @State private var busy = true
    @State private var action: Task<Void, Never>?
    @State private var ticket = UUID()
    @State private var proof: Proof?
    @State private var draft: Draft?
    @State private var savedNote: String?

    private struct Draft {
        let seconds: Int
        let proof: UUID
    }

    private struct Proof {
        let client: PulseAPIClient
        let epoch: UUID
        let deadline: TimeInterval
        let id = UUID()
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 9) {
            if showsTitle {
                Label("Disappearing messages", systemImage: "timer")
                    .font(.subheadline.weight(.semibold))
            }
            Text("New messages use the saved timer. Earlier messages keep their original expiration, if any.")
                .font(.caption).foregroundStyle(.secondary)
            if let reviewed = detail, let current = reviewed.ttlSeconds, let proof,
               ProcessInfo.processInfo.systemUptime < proof.deadline, owns(proof.epoch, proof.client.userId, proof.client) {
                if reviewBeforeSaving {
                    Text("Current timer: \(label(current))").font(.subheadline.weight(.semibold))
                }
                let requested = draft?.proof == proof.id ? draft?.seconds : nil
                ForEach(GroupInfoView.ttlPresets, id: \.seconds) { preset in
                    Button {
                        if reviewBeforeSaving {
                            guard !busy, self.proof?.id == proof.id,
                                  ProcessInfo.processInfo.systemUptime < proof.deadline else { return }
                            draft = current == preset.seconds ? nil : Draft(seconds: preset.seconds, proof: proof.id)
                            savedNote = nil
                        } else { choose(preset.seconds, reviewed: reviewed) }
                    } label: {
                        HStack {
                            Text(preset.label)
                            Spacer()
                            if current == preset.seconds && reviewBeforeSaving { Text("Current").font(.caption).foregroundStyle(.secondary) }
                            if (requested ?? current) == preset.seconds { Image(systemName: "checkmark").accessibilityHidden(true) }
                        }
                    }
                    .buttonStyle(.borderless)
                    .disabled(busy || (!reviewBeforeSaving && current == preset.seconds))
                    .accessibilityAddTraits((requested ?? current) == preset.seconds ? .isSelected : [])
                }
                if let requested, requested != current {
                    Text(requested == 0 ? "New messages won't have an auto-delete timer." :
                        "New messages will auto-delete after \(label(requested)).")
                        .font(.caption).foregroundStyle(.secondary)
                    Button("Save timer") {
                        guard draft?.proof == proof.id else { return }
                        choose(requested, reviewed: reviewed)
                    }.buttonStyle(.bordered).disabled(busy)
                }
                if busy { ProgressView("Saving timer…") }
            } else if busy {
                ProgressView("Loading disappearing-message timer")
            } else if let loadError {
                Text(loadError).font(.caption).foregroundStyle(.secondary)
                Button("Reload timer") { startRead() }.buttonStyle(.borderless)
            }
            if reviewBeforeSaving, let savedNote { Text(savedNote).font(.caption).foregroundStyle(.secondary) }
        }
        .padding(.vertical, 8)
        .task(id: "\(session.sessionGeneration):\(session.isForeground):\(session.authRejectedTick):\(room)") {
            action?.cancel(); action = nil
            detail = nil; proof = nil; draft = nil; savedNote = nil
            guard session.isForeground else { ticket = UUID(); return }
            await load()
        }
        .task(id: proof?.id) {
            guard let proof else { return }
            do { try await Task.sleep(for: .seconds(max(0, proof.deadline - ProcessInfo.processInfo.systemUptime))) } catch { return }
            guard !Task.isCancelled, self.proof?.id == proof.id, !busy else { return }
            detail = nil; self.proof = nil; draft = nil; savedNote = nil
            loadError = "Refresh to review the current timer."
        }
        .onDisappear {
            ticket = UUID(); detail = nil; proof = nil; draft = nil; savedNote = nil
            action?.cancel(); action = nil
        }
    }

    private func owns(_ epoch: UUID, _ owner: String, _ client: PulseAPIClient) -> Bool {
        !Task.isCancelled && owner == client.userId && session.ownsForegroundSignIn(client, epoch: epoch)
    }

    private func label(_ seconds: Int) -> String {
        GroupInfoView.ttlPresets.first { $0.seconds == seconds }?.label ?? "Unavailable"
    }

    private func startRead() {
        guard !busy else { return }
        action?.cancel()
        action = Task { await load() }
    }

    private func load(preserving notice: String? = nil) async {
        let read = UUID(), epoch = session.sessionGeneration, client = session.api
        let owner = client.userId
        guard !owner.isEmpty, owns(epoch, owner, client) else {
            busy = false; loadError = "Sign in to review this timer."; return
        }
        ticket = read; detail = nil; proof = nil; draft = nil; savedNote = nil; busy = true; loadError = nil
        let deadline = ProcessInfo.processInfo.systemUptime + 30
        do {
            let snapshot = try await client.conversationDetail(id: room, userId: owner)
            guard ticket == read, owns(epoch, owner, client) else { return }
            guard snapshot.id == room, snapshot.isSelf != true,
                  snapshot.members.filter({ $0.id == owner }).count == 1,
                  let seconds = snapshot.ttlSeconds, GroupInfoView.ttlPresets.contains(where: { $0.seconds == seconds }),
                  let revision = snapshot.ttlRevision, revision >= 0, revision < Int64.max else {
                loadError = "The timer isn't available for this chat."; busy = false; return
            }
            guard ProcessInfo.processInfo.systemUptime < deadline else {
                loadError = "Refresh to review the current timer."; busy = false; return
            }
            detail = snapshot
            proof = Proof(client: client, epoch: epoch, deadline: deadline)
            if let notice { session.toasts.show(notice) }
            busy = false
        } catch {
            guard ticket == read, owns(epoch, owner, client) else { return }
            loadError = notice ?? RoomViewModel.describe(error); busy = false
        }
    }

    private func choose(_ seconds: Int, reviewed: WireConversationSummary) {
        guard !busy, detail == reviewed, reviewed.ttlSeconds != seconds, let proof,
              (!reviewBeforeSaving || (draft?.seconds == seconds && draft?.proof == proof.id)),
              ProcessInfo.processInfo.systemUptime < proof.deadline else { return }
        let epoch = proof.epoch, client = proof.client, owner = proof.client.userId
        guard owns(epoch, owner, client) else { return }
        let write = UUID(); ticket = write; busy = true; savedNote = nil
        let deadline = ProcessInfo.processInfo.systemUptime + 30
        action?.cancel()
        action = Task {
            do {
                let accepted = try await client.setDisappearingTtl(room, userId: owner, ttlSeconds: seconds, reviewed: reviewed)
                guard ticket == write, owns(epoch, owner, client) else { return }
                draft = nil; busy = false
                if deadline > ProcessInfo.processInfo.systemUptime {
                    detail = accepted
                    self.proof = Proof(client: client, epoch: epoch, deadline: deadline)
                } else {
                    detail = nil; self.proof = nil
                    loadError = "Reload to review the current timer."
                }
                session.noteInboxChanged()
                if reviewBeforeSaving { savedNote = "Saved: " + label(seconds) }
                else { session.toasts.show(seconds == 0 ? "Disappearing messages off." : "Timer updated for new messages.") }
                onChanged()
            } catch {
                guard ticket == write, owns(epoch, owner, client) else { return }
                session.noteInboxChanged()
                await load(preserving: RoomViewModel.describe(error))
            }
        }
    }
}
