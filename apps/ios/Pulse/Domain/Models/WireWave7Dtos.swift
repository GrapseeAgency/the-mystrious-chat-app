import Foundation

// Wave 7 - collaboration & hub wire DTOs (F-RO / F-HB).
// Mirror of the live gateway JSON routes audited in worklog
// "Task ID: 7-a" - red packets, whiteboard, kanban, events,
// reminders, games, tournaments, leaderboard, hub economy.
// Tolerant decode: only id-critical fields stay required;
// everything else decodes as nil/default so older relays never
// crash the surface.

// MARK: - Red packets (F-RO-02)

public struct WireRedPacketStub: Codable, Hashable, Sendable {
    public let id: String
    public let total: Int?
    public let count: Int?
    public let grabbed: Int?
    public let note: String?
    public let expiresAt: String?
    public let status: String?
    public let senderId: String?
}

public struct WireRedPacketCreateResult: Codable, Sendable {
    // Section 10 item 13: replay receipt for the durable creation identity.
    public var replayed: Bool? = nil
    public let message: WireChatMessage?
    public let packet: WireRedPacketStub?
}

public struct WireRedPacketGrabRow: Codable, Hashable, Sendable {
    public let userId: String?
    public let name: String?
    public let amount: Int?
    public let createdAt: String?
}

public struct WireRedPacketDetail: Codable, Hashable, Sendable {
    public let packet: WireRedPacketStub?
    public let senderName: String?
    public let grabs: [WireRedPacketGrabRow]?
    public let myGrab: Int?
    public let isMine: Bool?
}

public struct WireRedPacketGrabResult: Codable, Hashable, Sendable {
    public var alreadyGrabbed: Bool? = nil
    public let amount: Int
    public let grabbed: Int?
    public let count: Int?
}

/// kind == "redpacket" payload JSON: {packetId, total, count, note}.
public struct WireRedPacketPayload: Codable, Hashable, Sendable {
    public let packetId: String
    public let total: Int?
    public let count: Int?
    public let note: String?
}

// MARK: - Whiteboard (F-RO-03)

public struct WireWhiteboardStroke: Codable, Hashable, Sendable {
    public let id: String
    public let userId: String?
    public let color: String?
    public let width: Double?
    /// Normalized [x, y] pairs, each 0..1.
    public let points: [[Double]]?
    public let createdAt: String?
    public var clientId: String? = nil
}

public struct WireWhiteboardPage: Codable, Sendable {
    // Section 10 item 10: bounded stroke pages past the 4000-stroke snapshot.
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public var operationsVersion: Int? = nil
    public var complete: Bool? = nil
    public var boardVersion: Int64? = nil
    public var canClear: Bool? = nil
    public var canDraw: Bool? = nil
    public var unchanged: Bool? = nil
    public var strokes: [WireWhiteboardStroke]?
    public let serverTime: Int64?
    public let resetAt: Int64?
}

public struct WireWhiteboardStrokePost: Codable, Equatable, Sendable {
    public let color: String
    public let width: Double
    public let points: [[Double]]
    public var clientId: String? = nil
    public var baseResetAt: Int64? = nil
}

public struct WireWhiteboardPostResult: Codable, Sendable {
    public let ids: [String]?
    public let created: Int?
    public let serverTime: Int64?
    public var clientIds: [String]? = nil
    public var retiredClientIds: [String]? = nil
}

public struct WireWhiteboardUndoResult: Codable, Sendable {
    public let success: Bool?
    public let removedId: String?
    public let serverTime: Int64?
}

public struct WireWhiteboardClearResult: Codable, Sendable {
    public let success: Bool?
    public let reset: Bool?
    public let at: Int64?
    public let cleared: Int?
    public let serverTime: Int64?
}

// MARK: - Kanban (F-RO-04)

public struct WireKanbanCard: Codable, Hashable, Sendable {
    public let id: String
    public let conversationId: String?
    public let title: String?
    public let column: String?
    public let position: Int?
    public let assigneeId: String?
    public let assigneeName: String?
    public let createdById: String?
    public let createdByName: String?
    public let createdAt: String?
    public let updatedAt: String?
    public let sourceMessageId: String?
    public var sourceRevoked: Bool? = nil
    public var cardRevision: Int64? = nil
}

public struct WireKanbanAssignee: Codable, Hashable, Sendable, Identifiable {
    public let id: String
    public let name: String
}

public struct WireKanbanPage: Codable, Sendable {
    // Section 10 items 7/8: board revision + bounded board pages.
    public var boardRev: Int? = nil
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let boardReceiptVersion: Int
    public let userId: String
    public let conversationId: String
    public let cards: [WireKanbanCard]
    public var assignees: [WireKanbanAssignee]? = nil
    public var canEdit: Bool? = nil
    public var canModerate: Bool? = nil
}

public struct WireKanbanCardEnvelope: Codable, Sendable {
    public let boardReceiptVersion: Int
    public let userId: String
    public let conversationId: String
    public let card: WireKanbanCard?
    public var clientId: String? = nil
    public var reviewedSourceMessageId: String? = nil
    public var replayed: Bool? = nil
    public var previousRevision: Int64? = nil
}

// MARK: - Events (F-RO-05)

public struct WireEventRsvp: Codable, Hashable, Sendable {
    public let id: String?
    public let eventId: String?
    public let userId: String?
    public let name: String?
    public let status: String?
    public let checkedInAt: String?
}

public struct WireEventCounts: Codable, Hashable, Sendable {
    public let going: Int?
    public let maybe: Int?
    public let no: Int?
}

public struct WireGroupEvent: Codable, Hashable, Sendable {
    public let id: String
    public let title: String?
    public let description: String?
    public let location: String?
    public let startsAt: String?
    public let createdById: String?
    public let createdByName: String?
    public let rsvps: [WireEventRsvp]?
    public let counts: WireEventCounts?
    public let myStatus: String?
}

public struct WireEventsPage: Codable, Sendable {
    public var canManageEvents: Bool? = nil
    // Section 10 items 2/3: per-room revision + bounded history continuation.
    public var eventsRev: Int? = nil
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let events: [WireGroupEvent]
}

public struct WireEventEnvelope: Codable, Sendable {
    public let event: WireGroupEvent?
}

public struct WireRsvpResult: Codable, Sendable {
    public let eventReceiptVersion: Int?
    public let eventId: String?
    public let userId: String?
    public let rsvp: WireEventRsvp?
    public let counts: WireEventCounts?
}

public struct WireCheckinStamp: Codable, Hashable, Sendable {
    public let id: String?
    public let eventId: String?
    public let userId: String?
    public let status: String?
    public let checkedInAt: String?
}

public struct WireCheckinResult: Codable, Sendable {
    public let eventReceiptVersion: Int?
    public let eventId: String?
    public let userId: String?
    public let checkIn: WireCheckinStamp?
    public let xpAwarded: Bool?
    public let checkedInCount: Int?
    public let alreadyCheckedIn: Bool?
    public let conversationId: String?
}

// MARK: - Reminders (F-RO-06)

public struct WireReminderConversation: Codable, Hashable, Sendable {
    public let id: String?
    public let name: String?
    public let isGroup: Bool?
}

public struct WireReminderItem: Codable, Hashable, Sendable {
    public let id: String
    public let conversationId: String?
    public let messageId: String?
    public let note: String?
    public let remindAt: String?
    public let firedAt: String?
    public let createdAt: String?
    public let conversation: WireReminderConversation?
    public let snippet: String?
}

public struct WireRemindersPage: Codable, Sendable {
    public let items: [WireReminderItem]
    public var nextCursor: String? = nil
    public var reminderVersion: Int? = nil
}

public struct WireReminderEnvelope: Codable, Sendable {
    public let item: WireReminderItem?
}

public struct WireReminderResolve: Codable, Sendable {
    public let ok: Bool?
    public let firedAt: String?
}

// MARK: - Games (F-RO-07)

public struct WireGamePlayer: Codable, Hashable, Sendable {
    public let id: String
    public let name: String?
    public let color: String?
}

public struct WireGameMatch: Codable, Hashable, Sendable {
    public var revision: Int? = nil
    public let id: String
    public let conversationId: String?
    public let game: String?
    public let playerXId: String?
    public let playerOId: String?
    /// 9-char board string (' ' | 'X' | 'O').
    public let board: String?
    public let turn: String?
    public let status: String?
    public let winnerId: String?
    public let winLine: [Int]?
    public let moveCount: Int?
    public let createdAt: String?
    public let updatedAt: String?
}

public struct WireGameDetail: Codable, Sendable {
    public let match: WireGameMatch?
    public let playerX: WireGamePlayer?
    public let playerO: WireGamePlayer?
}

public struct WireGameMatchCreateResult: Codable, Sendable {
    public let clientId: String?
    public let replayed: Bool?
    public let match: WireGameMatch?
    public let message: WireChatMessage?
}

public struct WireGamesPage: Codable, Sendable {
    // Section 11 item 11: cursor pages walk past the legacy 25-row boundary.
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let matches: [WireGameMatch]
}

/// kind == "game" payload JSON: {matchId, game}.
public struct WireGamePayload: Codable, Hashable, Sendable {
    public let matchId: String
    public let game: String?
}

// MARK: - Tournaments (F-RO-08)

public struct WireTournamentEntry: Codable, Hashable, Sendable {
    public let userId: String?
    public let name: String?
    public let color: String?
    public let points: Int?
    public let wins: Int?
    public let losses: Int?
    public let draws: Int?
    public let joinedAt: String?
    public let id: String?
    public let tournamentId: String?
}

public struct WireTournamentSummary: Codable, Hashable, Sendable {
    public var revision: Int? = nil
    public var canFinish: Bool? = nil
    public var joined: Bool? = nil
    public let id: String
    public let conversationId: String?
    public let name: String?
    public let game: String?
    public let status: String?
    public let playerCount: Int?
    public let createdAt: String?
    public let endsAt: String?
    public let entries: [WireTournamentEntry]?
}

public struct WireTournamentsPage: Codable, Sendable {
    // Section 11 item 11: cursor pages walk past the legacy 5-row boundary.
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let tournaments: [WireTournamentSummary]
}

public struct WireTournamentEnvelope: Codable, Sendable {
    public let tournament: WireTournamentSummary?
}

public struct WireTournamentCreateResult: Codable, Sendable {
    public let clientId: String?
    public let replayed: Bool?
    public let tournament: WireTournamentSummary?
    public let message: WireChatMessage?
}

public struct WireTournamentJoinResult: Codable, Sendable {
    public let entry: WireTournamentEntry?
}

/// kind == "tournament" payload JSON: {tournamentId, name, game}.
public struct WireTournamentPayload: Codable, Hashable, Sendable {
    public let tournamentId: String
    public let name: String?
    public let game: String?
}

// MARK: - Leaderboard (F-RO-09)

public struct WireLeaderboardRow: Codable, Hashable, Sendable {
    public let userId: String?
    public let name: String?
    public let color: String?
    public let xp: Int?
    public let messageCount: Int?
    public let gameWins: Int?
    public let tournamentPoints: Int?
}

public struct WireLeaderboardPage: Codable, Sendable {
    public var leaderboardVersion: Int? = nil
    public var userId: String? = nil
    public var conversationId: String? = nil
    public var scope: String? = nil
    public let rows: [WireLeaderboardRow]?
}

// MARK: - Hub economy (F-HB-01…10)

public struct WireLedgerEntry: Codable, Hashable, Sendable {
    public let id: String?
    public let kind: String?
    public let asset: String?
    public let amount: Int?
    public let note: String?
    public let counterpartyId: String?
    public let createdAt: String?
}

public struct WireCheckinWalletResult: Codable, Sendable {
    public let wallet: WireWallet?
    public let reward: Int?
    public let streak: Int?
}

public struct WireTransferTo: Codable, Hashable, Sendable {
    public let id: String?
    public let name: String?
    public let username: String?
}

public struct WireTransferResult: Codable, Sendable {
    public var clientId: String? = nil
    public let wallet: WireWallet?
    public let to: WireTransferTo?
}

public struct WireSwapRates: Codable, Hashable, Sendable {
    public let pcPerGemBuy: Int?
    public let pcPerGemSell: Int?
}

public struct WireSwapStats: Codable, Hashable, Sendable {
    public let swaps: Int?
    public let pcBought: Int?
    public let pcSold: Int?
    public let circulatingCoins: Int?
    public let circulatingGems: Int?
}

public struct WireSwapPage: Codable, Sendable {
    public let rates: WireSwapRates?
    public let stats: WireSwapStats?
}

public struct WireSwapResult: Codable, Sendable {
    public var clientId: String? = nil
    public let wallet: WireWallet?
    public let note: String?
}

public struct WireHubTask: Codable, Hashable, Sendable {
    public var revision: Int? = nil
    public let ownerId: String?
    public let id: String
    public let title: String?
    public let status: String?
    public let createdAt: String?
    public let updatedAt: String?
}

public struct WireHubTasksPage: Codable, Sendable {
    public var taskVersion: Int? = nil
    // Section 10 item 5: bounded task history continuation.
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let userId: String
    public let tasks: [WireHubTask]
}

public struct WireHubTaskEnvelope: Codable, Sendable {
    public let task: WireHubTask?
}

public struct WireMarketSeller: Codable, Hashable, Sendable {
    public let id: String?
    public let name: String?
    public let username: String?
    public let color: String?
}

public struct WireMarketListing: Codable, Hashable, Sendable {
    public let id: String
    public let title: String?
    public let description: String?
    public let price: Int?
    public let asset: String?
    public let status: String?
    public let createdAt: String?
    public let seller: WireMarketSeller?
    public let buyer: WireMarketSeller?
    public let mine: Bool?
}

public struct WireMarketPage: Codable, Sendable {
    // Section 11 item 3: bounded board pages walk past the legacy 60-row
    // cap; without limit/cursor the legacy shape (no paging fields) is kept.
    public var hasMore: Bool? = nil
    public var nextCursor: String? = nil
    public let marketVersion: Int
    public let userId: String
    public let listings: [WireMarketListing]
}

public struct WireMarketListingEnvelope: Codable, Sendable {
    public let marketVersion: Int
    public let userId: String
    public let listing: WireMarketListing?
    // Section 11 item 1: replay receipt for the durable listing identity
    // (var + nil default keeps the memberwise init for existing call sites).
    public var replayed: Bool? = nil
    public var clientId: String? = nil
}

public struct WireMarketBuyResult: Codable, Sendable {
    public let marketVersion: Int
    public let userId: String
    public let listingId: String
    public let ok: Bool?
    public let wallet: WireWallet?
}

public struct WireHubLogUser: Codable, Hashable, Sendable {
    public let id: String?
    public let name: String?
    public let username: String?
    public let color: String?
}

public struct WireHubLog: Codable, Hashable, Sendable {
    public let id: String?
    public let kind: String?
    public let message: String?
    /// RAW JSON string on the wire - never parsed server-side.
    public let meta: String?
    public let createdAt: String?
    public let user: WireHubLogUser?
}

public struct WireHubLogsPage: Codable, Sendable {
    public let activityVersion: Int
    public let userId: String
    public let logs: [WireHubLog]
}

public struct WireAppInstallState: Codable, Hashable, Sendable {
    public let appVersion: Int
    public let appId: String
    public let userId: String
    public let installed: Bool?
    public let status: String?
    public let installedAt: String?
    public let installs: Int?
    public let installers: [WireHubLogUser]?
    // Section 11 items 6/8: the user's install revision rides every
    // snapshot; a replayed connect/disconnect is an ACKNOWLEDGEMENT.
    public var installsRev: Int? = nil
    public var replayed: Bool? = nil
}

public struct WireAppInstallResult: Codable, Sendable {
    public let appVersion: Int
    public let appId: String
    public let userId: String
    public let installed: Bool?
    public let status: String?
    public let installs: Int?
    public let installedAt: String?
    public let installers: [WireHubLogUser]?
    // Section 11 item 8: per-app write snapshots carry the revision + the
    // replay receipt (a replay returns the untouched current snapshot).
    public var installsRev: Int? = nil
    public var replayed: Bool? = nil
}

/// Section 11 item 6 - ONE batch snapshot for the whole catalog
/// (GET /api/hub/apps/installs). Rows cover every catalog id in server
/// order; the batch shape is leaner than the per-app snapshot (no
/// appVersion/userId per row - the envelope owns them), so it decodes
/// into its own row type.
public struct WireAppInstallBatchRow: Codable, Hashable, Sendable {
    public let appId: String
    public let order: Int?
    public let installed: Bool?
    public let installedAt: String?
}

public struct WireAppInstallsBatch: Codable, Sendable {
    public var appVersion: Int?
    public var userId: String?
    public var installsRev: Int?
    public var apps: [WireAppInstallBatchRow]?
}

public struct WireAppCommunity: Codable, Sendable {
    public let appVersion: Int
    public let appId: String
    public let userId: String
    public let conversation: WireConversationSummary?
    public let memberCount: Int?
    public let joined: Bool?
}

// MARK: - Hub catalog (bundled JSON, generated from src/lib/hub-catalog.ts)

public struct HubCatalogApp: Codable, Hashable, Sendable {
    public let n: Int
    public let name: String
    public let nav: String?
    public let input: String?
    public let category: String?
    public let secret: String?
}

public struct HubCatalogCategory: Codable, Hashable, Sendable {
    public let slug: String
    public let label: String
    public let blurb: String?
    public let from: String?
    public let to: String?
}

public struct HubCatalog: Codable, Sendable {
    public let apps: [HubCatalogApp]
    public let categories: [HubCatalogCategory]
    public let taglines: [String: String]
}
