import CryptoKit
import Foundation
import GRDB

struct PulsePendingMaskStart: Codable, Equatable, Sendable {
    let avatar: String
    let id: String

    var isValid: Bool {
        ["hare", "heron", "moth", "fox"].contains(avatar) && UUID(uuidString: id) != nil
    }
}

/// GRDB (SQLite) local cache - the iOS mirror of Android's Room schema.
/// Offline-first: reads come from here, refreshes upsert from the wire.
///
/// Wave 0 v2 - adds the offline core: `outbox` (queued sends) + `draft`
/// (per-conversation composer state), mirroring Android Room v4 and the web
/// outbox/drafts stores. v1 stays untouched (non-destructive GRDB migrator
/// applies v1 → v2 in order on any database).
/// W1-DATA-B v3 - full-fidelity message cache (mirrors Android Room v5 / spec
/// §3): the message table gains parentId (THREAD ROOT - replyToId keeps the
/// inline-quote id), the media columns, editedAt/deletedAt, reactionsJson
/// (grouped [{emoji,userIds}] parity) and senderColor. `upsert(messages:)`
/// persists ALL of them - the lossy v2 cache is over.
/// W2-DATA-B v4 - Wave 2 message depth (spec §2.2, mirrors Android Room v6):
/// the message table gains the view-once burn stamp (viewedAt), the voice
/// transcript cache (transcript/transcribedAt), pollJson + linkPreviewJson
/// objects and topicId; NEW tables topics (Zulip-style sub-streams) and
/// savedMessages (saved-library mirror). All additive, same non-destructive
/// migrator - v1 stays untouched.
/// W3-b v5 - Wave 3 native calls: `callLogCache` (GET /api/calls mirror,
/// server-capped at 50 rows) and `callLogQueue` (offline queue for the
/// single-writer POST /api/calls - network-failed rows flush on socket
/// reconnect / app start, mirroring the PulseOutboxEngine trigger style).
public final class PulseStore: Sendable {
    /// Legacy pulse.sqlite is intentionally left untouched: its rows have no
    /// provable account ownership. Never adopt another user's pending sends.
    public static func accountFilename(gateway: String, viewerId: String) -> String {
        let origin = gateway.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
        let identity = "\(origin.utf8.count):\(origin)\(viewerId.utf8.count):\(viewerId)"
        let digest = SHA256.hash(data: Data(identity.utf8))
            .map { String(format: "%02x", $0) }.joined()
        return "pulse-account-\(digest).sqlite"
    }

    public static func openAccount(gateway: String, viewerId: String) throws -> PulseStore {
        let directory = try FileManager.default.url(
            for: .applicationSupportDirectory, in: .userDomainMask,
            appropriateFor: nil, create: true
        )
        return try PulseStore(path: directory.appendingPathComponent(
            accountFilename(gateway: gateway, viewerId: viewerId)
        ).path, composerOwner: viewerId)
    }

    let composerRetryAdmission = PulseComposerRetryAdmission()
    // Section 14 item 10 - internal (not private) so the legacy-recovery
    // extension in PulseLegacyDataRecovery.swift can drive the same queue
    // (ATTACH/import/verdict stamp stay inside the account connection).
    let dbQueue: DatabaseQueue
    private let draftCheckpoints: PulseDraftCheckpointJournal
    private let inboxSnapshotCommits: InboxSnapshotCommitOrder
    private let savedSnapshotVersions = MessageSnapshotVersions()
    private let messageSnapshotVersions = MessageSnapshotVersions()
    private let ownMaskSnapshotVersions = MessageSnapshotVersions()

    func messageSnapshotVersion(_ id: String) -> UInt64 { messageSnapshotVersions.version(id) }
    /// Capture before fetching a full projection. For send ACKs this fences the
    /// projected message fields, not acknowledgement of the original operation.
    func beginMessageSnapshot() -> UInt64 { messageSnapshotVersions.begin() }
    struct SupersededMessageReadState: Error {}

    let storageIdentity: String

    let composerOwner: String?
    public init(path: String, composerOwner: String? = nil) throws {
        self.composerOwner = composerOwner
        draftCheckpoints = PulseDraftCheckpointJournal(path: path)
        let identity = URL(fileURLWithPath: path).standardizedFileURL.path
        storageIdentity = identity
        inboxSnapshotCommits = InboxSnapshotOrders.shared.forStorage(identity)
        dbQueue = try DatabaseQueue(path: path)
        try migrator.migrate(dbQueue)
    }

    /// In-memory store (previews/tests).
    public init(owner: String? = nil) throws {
        composerOwner = owner
        draftCheckpoints = PulseDraftCheckpointJournal(path: nil)
        storageIdentity = "memory:" + UUID().uuidString
        inboxSnapshotCommits = InboxSnapshotCommitOrder()
        dbQueue = try DatabaseQueue()
        try migrator.migrate(dbQueue)
    }

    /// Retry metadata is account-scoped with the database. Terminal operation
    /// receipts are deliberately not touched by expiry of these admission holds.
    func holdOutboxRetry(scope: String, until: TimeInterval) throws -> TimeInterval {
        guard until.isFinite else { throw CocoaError(.coderInvalidValue) }
        let key = "outbox-retry:v1|" + SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
        return try dbQueue.write { db in
            let previous = try Double.fetchOne(db, sql: "SELECT updatedAt FROM wave7Cache WHERE key=?", arguments: [key]) ?? 0
            let deadline = max(previous, until)
            try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt", arguments: [key,scope,deadline])
            return deadline
        }
    }
    func outboxRetryDeadlines(now: TimeInterval) throws -> [String: TimeInterval] {
        try dbQueue.write { db in
            let prefix = "outbox-retry:v1|"
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key IN (SELECT key FROM wave7Cache WHERE substr(key,1,length(?))=? AND updatedAt<=? ORDER BY updatedAt LIMIT 500)", arguments: [prefix,prefix,now])
            let rows = try Row.fetchAll(db, sql: "SELECT json,updatedAt FROM wave7Cache WHERE substr(key,1,length(?))=? AND updatedAt>?", arguments: [prefix,prefix,now])
            return try Dictionary(rows.map { row in
                let scope: String = row["json"], until: Double = row["updatedAt"]
                guard until.isFinite else { throw CocoaError(.coderReadCorrupt) }
                return (scope,until)
            }, uniquingKeysWith: max)
        }
    }

    /// Compact consumption receipts survive; only independently acknowledged
    /// checkpoint bodies are removed. Persist the scan cursor across restarts.
    func pruneConsumedDraftCheckpoints() throws -> Int {
        let cursorKey = "draft-checkpoint-scan:v1"
        let cursor = try dbQueue.read { try String.fetchOne($0, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [cursorKey]) ?? "" }
        let page = try draftCheckpoints.page(after: cursor)
        guard !page.snapshots.isEmpty || !cursor.isEmpty || !page.next.isEmpty else { return 0 }
        // Rehydrate unsubmitted edit / displaced-window snapshots into the
        // recovery list, never into the outbound intent namespace. ACK the UUID
        // read, not whichever file a concurrent typing writer creates later.
        try dbQueue.write { db in
            for snapshot in page.snapshots {
                let owner = composerOwner ?? "local"
                let edit = snapshot.scope.hasPrefix("composer-local-edit:v1|\(owner)|")
                let detached = snapshot.scope.hasPrefix("composer-detached:v1|\(owner)|")
                guard try draftCheckpoints.read(snapshot.scope)?.id == snapshot.id else { continue }
                let ack = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [draftCheckpoints.receiptKey(snapshot.scope)])
                guard ack != snapshot.id.uuidString else { continue }
                // A marker read after the room transaction is authoritative.
                // Unknown legacy edit scopes are kept dormant, not re-exposed.
                let room: String?
                if edit || detached {
                    room = try Self.draftRecoveryRoom(db, key: snapshot.scope, json: snapshot.text, owner: owner)
                } else if !snapshot.scope.hasPrefix("composer-") {
                    room = try? PulseThreadDraft.scope(snapshot.scope).room
                } else {
                    room = nil
                }
                guard let room, !room.isEmpty else { continue }
                if try Self.dmRetired(db, room) {
                    if edit || detached {
                        try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: [snapshot.scope])
                    }
                    try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json",
                                   arguments: [draftCheckpoints.receiptKey(snapshot.scope),snapshot.id.uuidString])
                    continue
                }
                guard edit || detached else { continue }
                try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt", arguments: [snapshot.scope,snapshot.text,Date().timeIntervalSince1970])
                try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json", arguments: [draftCheckpoints.receiptKey(snapshot.scope),snapshot.id.uuidString])
            }
        }
        let consumed = try dbQueue.read { db in
            try page.snapshots.filter { snapshot in
                try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [draftCheckpoints.receiptKey(snapshot.scope)]) == snapshot.id.uuidString
            }
        }
        // Never unlink on the strength of an uncommitted SQLite transaction.
        for snapshot in consumed { try draftCheckpoints.remove(snapshot.scope, id: snapshot.id) }
        try dbQueue.write { db in
            try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json", arguments: [cursorKey,page.next])
        }
        return consumed.count
    }

    /// Section 14 item 7 - the ORDERED migration list (names stay contiguous
    /// v1...vN; every build appends). Exposed so acceptance tests can seed a
    /// database at ANY historical version and upgrade it to head.
    public static let migrations: [(name: String, run: (Database) throws -> Void)] = [
        ("v1", { db in
            try db.create(table: "conversation") { t in
                t.column("id", .text).primaryKey()
                t.column("kind", .text).notNull()
                t.column("title", .text).notNull()
                t.column("lastMessagePreview", .text)
                t.column("lastActivityAt", .text)
                t.column("unreadCount", .integer).notNull().defaults(to: 0)
                t.column("isPinned", .boolean).notNull().defaults(to: false)
                t.column("isMuted", .boolean).notNull().defaults(to: false)
                t.column("isArchived", .boolean).notNull().defaults(to: false)
            }
            try db.create(table: "message") { t in
                t.column("id", .text).primaryKey()
                t.column("conversationId", .text).notNull().indexed()
                t.column("authorId", .text).notNull()
                t.column("authorName", .text).notNull()
                t.column("kind", .text).notNull()
                t.column("body", .text).notNull()
                t.column("createdAt", .text).notNull()
                t.column("replyToId", .text)
                t.column("pinnedAt", .text)
            }
            // FTS5 mirror arrives with the offline-search wave (web parity).
        }),
        ("v2", { db in
            // Queued sends - web pulse-outbox.ts parity (MAX_QUEUE 50).
            try db.create(table: "outbox") { t in
                t.column("id", .integer).primaryKey(autoincrement: true)
                t.column("conversationId", .text).notNull()
                t.column("clientId", .text).notNull().unique()
                t.column("content", .text).notNull()
                t.column("kind", .text).notNull().defaults(to: "text")
                t.column("createdAt", .text).notNull()
                t.column("attempts", .integer).notNull().defaults(to: 0)
            }
            try db.create(indexOn: "outbox", columns: ["clientId"])
            // Per-conversation composer drafts (web pulse-drafts parity).
            try db.create(table: "draft") { t in
                t.column("conversationId", .text).primaryKey()
                t.column("text", .text).notNull()
                t.column("updatedAt", .text).notNull()
            }
        }),
        ("v3", { db in
            // W1-DATA-B - additive ALTERs only (spec §3): threads, media,
            // edit/delete tombstones, grouped reactions, sender color.
            try db.alter(table: "message") { t in
                t.add(column: "parentId", .text)
                t.add(column: "imagePath", .text)
                t.add(column: "audioPath", .text)
                t.add(column: "durationMs", .real)
                t.add(column: "filePath", .text)
                t.add(column: "fileName", .text)
                t.add(column: "fileSize", .integer)
                t.add(column: "editedAt", .text)
                t.add(column: "deletedAt", .text)
                t.add(column: "reactionsJson", .text).notNull().defaults(to: "[]")
                t.add(column: "senderColor", .text)
            }
        }),
        ("v4", { db in
            // W2-DATA-B - additive ALTERs only (spec §2.2): view-once burn
            // stamp, voice-transcript cache, poll + link-preview JSON cards,
            // topic filing. pollJson/linkPreviewJson are nullable (nil = no
            // card), unlike the NOT-NULL reactionsJson v3 default.
            try db.alter(table: "message") { t in
                t.add(column: "viewedAt", .text)
                t.add(column: "transcript", .text)
                t.add(column: "transcribedAt", .text)
                t.add(column: "pollJson", .text)
                t.add(column: "linkPreviewJson", .text)
                t.add(column: "topicId", .text)
            }
            // Zulip-style topic rail (General is NOT a row - unfiltered room).
            try db.create(table: "topics") { t in
                t.column("id", .text).primaryKey()
                t.column("conversationId", .text).notNull().indexed()
                t.column("name", .text).notNull()
                // R18-b - topic emoji values are icon IDS (server default 'chat').
                t.column("emoji", .text).notNull().defaults(to: "chat")
                t.column("lastMessageAt", .text)
                t.column("messageCount", .integer).notNull().defaults(to: 0)
            }
            // Saved-library projection (paged GET /api/users/{id}/saved) -
            // the message row itself lives in `message` via upsert(savedItems:).
            try db.create(table: "savedMessages") { t in
                t.column("messageId", .text).primaryKey()
                t.column("conversationId", .text).notNull()
                t.column("savedAt", .text).notNull()
            }
            try db.create(indexOn: "savedMessages", columns: ["conversationId"])
        }),
        ("v5", { db in
            // W3-b - Wave 3 call history cache. Peer identity is denormalized
            // (the server resolves the OTHER party per viewer; the cache must
            // render offline exactly what GET /api/calls renders online).
            try db.create(table: "callLogCache") { t in
                t.column("id", .text).primaryKey()
                t.column("conversationId", .text).notNull()
                t.column("callerId", .text).notNull()
                t.column("calleeId", .text).notNull()
                t.column("kind", .text).notNull().defaults(to: "voice")
                t.column("status", .text).notNull()
                t.column("durationSec", .integer).notNull().defaults(to: 0)
                t.column("startedAt", .text).notNull()
                t.column("outgoing", .boolean).notNull().defaults(to: false)
                t.column("peerId", .text).notNull().defaults(to: "")
                t.column("peerName", .text).notNull().defaults(to: "Unknown")
                t.column("peerUsername", .text)
                t.column("peerColor", .text)
                t.column("peerAvatar", .text)
            }
            try db.create(indexOn: "callLogCache", columns: ["startedAt"])
            // Offline queue for the single-writer POST /api/calls (payloadJson
            // UNIQUE dedupes double-enqueues exactly like outbox.clientId).
            try db.create(table: "callLogQueue") { t in
                t.column("id", .integer).primaryKey(autoincrement: true)
                t.column("payloadJson", .text).notNull().unique()
                t.column("attempts", .integer).notNull().defaults(to: 0)
                t.column("createdAt", .text).notNull()
            }
        }),
        ("v6", { db in
            // W4 - stories snapshot cache. One canonical JSON blob per key
            // ("stories:<viewerId>"), mirroring Android's Room v8 story_cache:
            // the tray renders instantly on cold start and offline, and the
            // next successful fetch overwrites it. Pure cache - server truth
            // (viewedByMe/viewCount/expiresAt) always wins on reconcile.
            try db.create(table: "storyCache") { t in
                t.column("key", .text).primaryKey()
                t.column("groupsJson", .text).notNull()
                t.column("updatedAt", .integer).notNull()
            }
        }),
        ("v7", { db in
            // W7 - collaboration & hub snapshot cache (storyCache precedent:
            // one canonical JSON blob per key) + the raw rich-object carrier
            // payload column on messages. Non-destructive additive only.
            try db.create(table: "wave7Cache") { t in
                t.column("key", .text).primaryKey()
                t.column("json", .text).notNull()
                t.column("updatedAt", .integer).notNull()
            }
            try db.alter(table: "message") { t in
                t.add(column: "payloadJson", .text)
            }
        }),
        ("v8", { db in
            // R1-W2B - additive ALTERs only:
            //   • outbox.payloadJson - the queued FORWARD envelope (D28:
            //     F-MS-10 "queued if offline"; carries kind + stored media
            //     paths so the flush re-POSTs the exact forward body).
            //   • message.translationsJson - persisted LLM translations
            //     (F-MD-06; the translation:added relay + POST /translate
            //     responses cache offline).
            try db.alter(table: "outbox") { t in
                t.add(column: "payloadJson", .text)
            }
            try db.alter(table: "message") { t in
                t.add(column: "translationsJson", .text)
            }
        }),
        ("v9", { db in
            try db.alter(table: "outbox") { t in t.add(column: "failureReason", .text) }
        }),
        ("v10", { db in
            try db.alter(table: "message") { t in
                t.add(column: "wireJson", .text)
                t.add(column: "expiresAtEpoch", .double)
            }
            // Older caches omitted TTL and view-once flags. Treat them as
            // unknown, not permanent/unrestricted media. Keep durable local
            // operations and drafts; confirmed history reloads from the server.
            try db.execute(sql: "DELETE FROM message WHERE substr(id, 1, 6) != 'local_'")
            try db.execute(sql: "UPDATE conversation SET lastMessagePreview = NULL")
        }),
        ("v11", { db in
            try db.alter(table: "conversation") { t in t.add(column: "wireJson", .text) }
            try db.execute(sql: "UPDATE conversation SET lastMessagePreview = NULL, unreadCount = 0")
        }),
        ("v12", { db in
            try db.execute(sql: "CREATE INDEX IF NOT EXISTS message_quote_source ON message(replyToId)")
            try db.execute(sql: "CREATE INDEX IF NOT EXISTS message_thread_parent ON message(parentId)")
            try PulseStore.repairCachedQuotes(db: db, changedId: nil)
        }),
        ("v13", { db in
            // Old decoding stored malformed non-null expiry as SQL NULL.
            // Rebuild only those ambiguous rows from their retained envelope.
            var after = ""
            while true {
                let rows = try Row.fetchAll(db, sql: "SELECT id, wireJson FROM message WHERE expiresAtEpoch IS NULL AND wireJson IS NOT NULL AND id > ? ORDER BY id LIMIT 200", arguments: [after])
                guard let last = rows.last, let lastID: String = last["id"] else { break }
                for row in rows {
                    guard let id: String = row["id"], let wire: String = row["wireJson"] else { continue }
                    let decoded = try? JSONDecoder().decode(WireChatMessage.self, from: Data(wire.utf8))
                    let expiry: TimeInterval?
                    if let decoded { expiry = PulseRemediationLogic.expiryEpoch(decoded.expiresAt) }
                    else { expiry = -Double.greatestFiniteMagnitude }
                    if let expiry { try db.execute(sql: "UPDATE message SET expiresAtEpoch = ? WHERE id = ?", arguments: [expiry, id]) }
                }
                after = lastID
            }
            try PulseStore.repairCachedQuotes(db: db, changedId: nil)
        }),
        ("v14", { db in
            try db.alter(table: "topics") { t in t.add(column: "unreadCount", .integer) }
        }),
        ("v15", { db in
            try db.alter(table: "topics") { t in t.add(column: "readStateJson", .text) }
        }),
        ("v16", { db in
            // R42 - unsent staged attachment selections (rehydration after
            // process death), durable consumption receipts, and the
            // active-recording journal (interrupted-recording reconstruction).
            try db.create(table: "stagedAttachment") { t in
                t.column("selectionId", .text).primaryKey()
                // One staged selection per room: the UNIQUE constraint backs
                // the ON CONFLICT(conversationId) upsert.
                t.column("conversationId", .text).notNull().unique()
                t.column("kind", .text).notNull()
                t.column("dataUrl", .text).notNull()
                t.column("caption", .text).notNull().defaults(to: "")
                t.column("viewOnce", .boolean).notNull().defaults(to: false)
                t.column("fileName", .text)
                t.column("fileSize", .integer)
                t.column("durationMs", .double)
                t.column("replyToId", .text)
                t.column("parentId", .text)
                t.column("topicId", .text)
                t.column("anon", .boolean).notNull().defaults(to: false)
                t.column("revision", .integer).notNull().defaults(to: 0)
                t.column("createdAt", .double).notNull()
            }
            try db.create(table: "attachmentReceipt") { t in
                t.column("selectionId", .text).primaryKey()
                t.column("conversationId", .text).notNull()
                t.column("outcome", .text).notNull()
                t.column("consumedAt", .double).notNull()
            }
            try db.create(table: "recordingJournal") { t in
                t.column("id", .text).primaryKey()
                t.column("conversationId", .text).notNull().indexed()
                t.column("filePath", .text).notNull()
                t.column("startedAt", .double).notNull()
                // GRDB columns are nullable by default; stopped/cancelled
                // start unset and gain a timestamp at their lifecycle edge.
                t.column("stoppedAt", .double)
                t.column("cancelledAt", .double)
            }
        }),
    ]

    /// The migrator for a database that may sit at ANY historical version.
    /// `through` builds a PREFIX of the ordered list (tests seed historical
    /// databases with it); production passes nil = head. There is NO
    /// eraseDatabaseOnSchemaChange anywhere - an unmet migration throws.
    public static func buildMigrator(through maxVersion: Int? = nil) -> DatabaseMigrator {
        var m = DatabaseMigrator()
        let limit = max(0, min(maxVersion ?? migrations.count, migrations.count))
        for migration in migrations.prefix(limit) {
            m.registerMigration(migration.name) { db in
                try migration.run(db)
            }
        }
        return m
    }

    private var migrator: DatabaseMigrator { Self.buildMigrator() }

    // stories cache (Wave 4)
    public func saveStoryCache(key: String, groupsJson: String, updatedAt: Int64) throws {
        try dbQueue.write { db in
            try db.execute(
                sql: "INSERT INTO storyCache (key, groupsJson, updatedAt) VALUES (:key, :json, :updatedAt) " +
                    "ON CONFLICT(key) DO UPDATE SET groupsJson = :json, updatedAt = :updatedAt",
                arguments: ["key": key, "json": groupsJson, "updatedAt": updatedAt],
            )
        }
    }

    public func loadStoryCache(key: String) throws -> (groupsJson: String, updatedAt: Int64)? {
        try dbQueue.read { db in
            let row = try Row.fetchOne(
                db,
                sql: "SELECT groupsJson, updatedAt FROM storyCache WHERE key = :key",
                arguments: ["key": key],
            )
            guard let row else { return nil }
            return (groupsJson: row["groupsJson"] as String, updatedAt: row["updatedAt"] as Int64)
        }
    }

    // Password observation stores only an opaque operation on the exact
    // credential-scoped key. This is not an editable draft or backup setting.
    static let passwordObservationLifetime: Int64 = 48 * 60 * 60 * 1_000
    func stagePasswordObservation(key: String, operation: String, now: Int64) throws -> Bool {
        try dbQueue.write { db in
            let prefix = "native-password-operation:v1|"
            try db.execute(sql: """
                DELETE FROM wave7Cache WHERE key IN (SELECT key FROM wave7Cache
                WHERE substr(key,1,length(?))=? AND updatedAt<=? ORDER BY updatedAt LIMIT 500)
                """, arguments: [prefix, prefix, now - Self.passwordObservationLifetime])
            try db.execute(sql: """
                INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?)
                ON CONFLICT(key) DO NOTHING
                """, arguments: [key, operation, now])
            return db.changesCount == 1
        }
    }

    func forgetPasswordObservation(key: String, operation: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?", arguments: [key, operation])
        }
    }

    // wave7 collaboration & hub snapshot cache (v7)
    public func saveWave7Cache(key: String, json: String, updatedAt: Int64) throws {
        try dbQueue.write { db in
            try db.execute(
                sql: "INSERT INTO wave7Cache (key, json, updatedAt) VALUES (:key, :json, :updatedAt) " +
                    "ON CONFLICT(key) DO UPDATE SET json = :json, updatedAt = :updatedAt",
                arguments: ["key": key, "json": json, "updatedAt": updatedAt],
            )
        }
    }

    public func deleteWave7Cache(key: String) throws {
        try dbQueue.write { db in try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key]) }
    }

    public func loadWave7Cache(key: String) throws -> (json: String, updatedAt: Int64)? {
        try dbQueue.read { db in
            let row = try Row.fetchOne(
                db,
                sql: "SELECT json, updatedAt FROM wave7Cache WHERE key = :key",
                arguments: ["key": key],
            )
            guard let row else { return nil }
            return (json: row["json"] as String, updatedAt: row["updatedAt"] as Int64)
        }
    }

    func enqueueRead(_ observation: PulseQueuedRead) throws -> PulseQueuedRead {
        let json = String(decoding: try JSONEncoder().encode(observation), as: UTF8.self)
        return try dbQueue.write { db in
            try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache (key, json, updatedAt) VALUES (?, ?, ?)",
                arguments: [observation.key, json, Int64(Date().timeIntervalSince1970 * 1000)])
            let retained = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [observation.key])!
            return try JSONDecoder().decode(PulseQueuedRead.self, from: Data(retained.utf8))
        }
    }

    private static func composerTreatmentKey(owner: String, room: String) -> String {
        "composer-treatment:v1|\(owner.utf8.count)|\(owner)\(room)"
    }

    private static func composerTreatment(_ db: Database, key: String) throws -> PulseComposerTreatment? {
        guard let raw = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key]) else { return nil }
        let marker = try JSONDecoder().decode(PulseComposerTreatment.self, from: Data(raw.utf8))
        guard marker.valid else { throw CocoaError(.fileReadCorruptFile) }
        return marker
    }

    func savedComposerTreatment(owner: String, room: String) throws -> PulseComposerTreatment? {
        guard composerOwner == owner, !room.isEmpty else { throw CocoaError(.userCancelled) }
        return try dbQueue.read { db in
            guard try !Self.dmRetired(db, room) else { throw CocoaError(.userCancelled) }
            return try Self.composerTreatment(db, key: Self.composerTreatmentKey(owner: owner, room: room))
        }
    }

    func changeComposerTreatment(owner: String, room: String, expected: PulseComposerTreatment?,
                                 replacement: PulseComposerTreatment?) throws {
        guard composerOwner == owner, !room.isEmpty, expected?.valid != false, replacement?.valid != false else {
            throw CocoaError(.userCancelled)
        }
        let key = Self.composerTreatmentKey(owner: owner, room: room)
        try dbQueue.write { db in
            guard try !Self.dmRetired(db, room), try Self.composerTreatment(db, key: key) == expected else {
                throw PulseAPIClient.Failure(kind: .validation,
                    message: "The interactive draft changed. Check its saved choice before sending.")
            }
            if let replacement {
                let value = String(decoding: try JSONEncoder().encode(replacement), as: UTF8.self)
                try db.execute(sql: "INSERT OR REPLACE INTO wave7Cache (key,json,updatedAt) VALUES (?,?,?)",
                    arguments: [key, value, Int64(Date().timeIntervalSince1970 * 1000)])
            } else {
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key])
            }
        }
    }

    // The database is already bound to the original account and gateway.
    // Keep only a hold bit, not an alias, identity, message, or replayable Mask.
    private static func knownOwnMaskHoldKey(owner: String, room: String) -> String {
        "mask-active-hold:v1|\(owner.utf8.count)|\(owner)" + room
    }

    private static func hasKnownOwnMaskHold(_ db: Database, owner: String, room: String) throws -> Bool {
        guard room.hasPrefix("g_") else { return false }
        return try Int.fetchOne(db, sql: "SELECT EXISTS (SELECT 1 FROM wave7Cache WHERE key = ?)",
            arguments: [knownOwnMaskHoldKey(owner: owner, room: room)]) == 1
    }

    private static let knownOwnMaskHoldMessage = "Confirm your mask status in the chat before sending under your name."

    private static func requireKnownOwnMaskResolvedForNamedSend(_ db: Database, owner: String, room: String) throws {
        if try hasKnownOwnMaskHold(db, owner: owner, room: room) {
            throw PulseAPIClient.Failure(kind: .validation, message: knownOwnMaskHoldMessage)
        }
    }

    func hasKnownOwnMaskHold(owner: String, room: String) throws -> Bool {
        guard composerOwner == owner else { throw CocoaError(.userCancelled) }
        return try dbQueue.read { try Self.hasKnownOwnMaskHold($0, owner: owner, room: room) }
    }

    func beginOwnMaskSnapshot() -> UInt64 { ownMaskSnapshotVersions.begin() }

    func applyOwnMaskSnapshot(_ page: WireOwnedMaskPage, owner: String, room: String, request: UInt64,
                              completing start: PulsePendingMaskStart? = nil) throws {
        let active = page.sessions.contains { $0.endedAt == nil && $0.revealedAt == nil }
        guard composerOwner == owner, room.hasPrefix("g_"),
              page.authoritativeActiveSnapshot || (active && start == nil) else {
            throw CocoaError(.userCancelled)
        }
        try dbQueue.write { db in
            // A stale read from a different presentation cannot erase the
            // hold committed by a newer validated read of this room.
            guard self.ownMaskSnapshotVersions.accepts(room, request: request) else { throw CocoaError(.userCancelled) }
            let key = Self.knownOwnMaskHoldKey(owner: owner, room: room)
            if active {
                try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache (key,json,updatedAt) VALUES (?,?,?)",
                    arguments: [key, "1", Int64(Date().timeIntervalSince1970 * 1000)])
            } else {
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key])
            }
            if let start {
                let startKey = pendingMaskStartKey(owner: owner, room: room)
                guard let raw = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [startKey]),
                      try Self.decodePendingMaskStart(raw) == start else { throw CocoaError(.fileReadCorruptFile) }
                // No crash can leave a confirmed active Mask with neither its
                // admitted start nor a durable hold before a named send.
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [startKey])
            }
            self.ownMaskSnapshotVersions.note([room], request: request)
        }
    }

    private static func pendingMaskStartPrefix(owner: String) -> String {
        "mask-start:v1|\(owner.utf8.count)|\(owner)"
    }

    private static func hasPendingMaskStart(_ db: Database, owner: String, room: String) throws -> Bool {
        guard room.hasPrefix("g_") else { return false }
        return try Int.fetchOne(db, sql: "SELECT EXISTS (SELECT 1 FROM wave7Cache WHERE key = ?)",
            arguments: [pendingMaskStartPrefix(owner: owner) + room]) == 1
    }

    private static func requireResolvedMaskStart(_ db: Database, owner: String, room: String) throws {
        if try hasPendingMaskStart(db, owner: owner, room: room) {
            throw PulseAPIClient.Failure(kind: .validation,
                message: "Confirm the pending mask change in this chat before sending.")
        }
    }

    func hasPendingMaskStart(room: String) throws -> Bool {
        guard let composerOwner else { return false }
        return try dbQueue.read { db in
            try Self.hasPendingMaskStart(db, owner: composerOwner, room: room)
        }
    }

    private func pendingMaskStartKey(owner: String, room: String) -> String {
        // Length prefix keeps scope unambiguous even for unexpected identifiers.
        Self.pendingMaskStartPrefix(owner: owner) + room
    }

    private static func decodePendingMaskStart(_ json: String) throws -> PulsePendingMaskStart {
        let pending = try JSONDecoder().decode(PulsePendingMaskStart.self, from: Data(json.utf8))
        guard pending.isValid else { throw CocoaError(.fileReadCorruptFile) }
        return pending
    }

    func pendingMaskStart(owner: String, room: String) throws -> PulsePendingMaskStart? {
        try loadWave7Cache(key: pendingMaskStartKey(owner: owner, room: room)).map {
            try Self.decodePendingMaskStart($0.json)
        }
    }

    func stagePendingMaskStart(_ pending: PulsePendingMaskStart, owner: String, room: String) throws {
        guard pending.isValid else { throw CocoaError(.fileWriteInvalidFileName) }
        let key = pendingMaskStartKey(owner: owner, room: room)
        let json = String(decoding: try JSONEncoder().encode(pending), as: UTF8.self)
        try dbQueue.write { db in
            try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache (key,json,updatedAt) VALUES (?,?,?)",
                arguments: [key, json, Int64(Date().timeIntervalSince1970 * 1000)])
            guard let raw = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key]),
                  try Self.decodePendingMaskStart(raw) == pending else { throw CocoaError(.fileWriteFileExists) }
        }
    }

    func finishPendingMaskStart(_ pending: PulsePendingMaskStart, owner: String, room: String) throws {
        let key = pendingMaskStartKey(owner: owner, room: room)
        try dbQueue.write { db in
            guard let raw = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key]),
                  try Self.decodePendingMaskStart(raw) == pending else { throw CocoaError(.fileReadCorruptFile) }
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key])
        }
    }

    func pendingReads(owner: String) throws -> [PulseQueuedRead] {
        try dbQueue.read { db in
            let prefix = "read-journal:v1|\(owner)|"
            return try String.fetchAll(db, sql: "SELECT json FROM wave7Cache WHERE substr(key, 1, length(?)) = ? ORDER BY updatedAt, key",
                arguments: [prefix, prefix]).map { try JSONDecoder().decode(PulseQueuedRead.self, from: Data($0.utf8)) }
        }
    }

    /// Called only after a validated exact HTTP ACK, never on enqueue or refusal.
    /// Merge into the current row so edits/deletions and other readers survive.
    @discardableResult
    func recordConfirmedRead(_ observation: PulseQueuedRead) throws -> Bool {
        let parts = observation.intent.split(separator: ".", omittingEmptySubsequences: false)
        guard parts.count == 2, !parts[0].isEmpty, !parts[1].isEmpty else { return false }
        let membership = String(parts[1])
        return try dbQueue.write { db in
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [observation.message]),
                  var message = Self.messageRow(from: row), message.id == observation.message, message.conversationId == observation.room,
                  !message.id.hasPrefix("local_"), !(message.readByMembershipIds ?? []).contains(membership) else { return false }
            message.readByMembershipIds = (message.readByMembershipIds ?? []) + [membership]
            try Self.writeMessage(message, db: db)
            return true
        }
    }

    /// A canonical GET may remove hidden/retired proof as well as add readers.
    /// Change only this field on the current row, preserving concurrent content.
    @discardableResult
    func replaceMessageReadState(conversationId: String, messageId: String, memberships: [String], snapshotVersion: UInt64? = nil) throws -> Bool {
        try dbQueue.write { db in
            if let snapshotVersion, messageSnapshotVersions.version(messageId) != snapshotVersion {
                throw SupersededMessageReadState()
            }
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [messageId]),
                  var message = Self.messageRow(from: row), message.conversationId == conversationId,
                  !message.id.hasPrefix("local_"), (message.readByMembershipIds ?? []) != memberships else { return false }
            message.readByMembershipIds = memberships
            try Self.writeMessage(message, db: db)
            return true
        }
    }

    /// Persist fair retry order without changing evidence or original authority.
    func deferRead(_ observation: PulseQueuedRead) throws {
        try dbQueue.write { db in
            let prefix = "read-journal:v1|\(observation.owner)|"
            for key in [observation.key, observation.legacyKey] {
                if let json = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key]),
                   let current = try? JSONDecoder().decode(PulseQueuedRead.self, from: Data(json.utf8)), current == observation {
                    try db.execute(sql: """
                        UPDATE wave7Cache SET updatedAt = (
                            SELECT COALESCE(MAX(updatedAt), 0) + 1 FROM wave7Cache
                            WHERE substr(key, 1, length(?)) = ?
                        ) WHERE key = ? AND json = ?
                        """, arguments: [prefix, prefix, key, json])
                }
            }
        }
    }

    func acknowledgeRead(_ observation: PulseQueuedRead) throws {
        try dbQueue.write { db in
            // Drain pre-upgrade records too, but never let their delayed ACK
            // remove a distinct newer visit. Both keys are checked atomically.
            for key in [observation.key, observation.legacyKey] {
                if let json = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key]),
                   let current = try? JSONDecoder().decode(PulseQueuedRead.self, from: Data(json.utf8)), current == observation {
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key])
                }
            }
        }
    }

    // Account-scoped access refusals use a reserved metadata namespace, not message tombstones.
    static func threadDenialKey(_ rootId: String) -> String { "thread-access-denied:v1|" + rootId }

    public struct ThreadAccessError: LocalizedError {
        public var errorDescription: String? { "This thread is unavailable. Your draft and saved replies are kept." }
    }

    private static func threadIsDenied(_ db: Database, rootId: String) throws -> Bool {
        try Bool.fetchOne(db, sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE key = ?)",
            arguments: [threadDenialKey(rootId)]) ?? false
    }

    public func threadAccessDenied(rootId: String) throws -> Bool {
        try dbQueue.read { try Self.threadIsDenied($0, rootId: rootId) }
    }

    public func denyThread(rootId: String) throws {
        try saveWave7Cache(key: Self.threadDenialKey(rootId), json: "denied", updatedAt: Int64(Date().timeIntervalSince1970 * 1000))
    }

    /// A valid refreshed parent and its rows commit with removal of the refusal.
    /// Ordinary message upserts can never clear a denial.
    public func acceptThreadSnapshot(rootId: String, roomId: String, messages: [WireChatMessage], snapshotRequest: UInt64? = nil) throws -> WireThreadPage {
        try dbQueue.write { db in
            var replies: [WireChatMessage] = []
            let accepted = messages.filter { $0.conversationId == roomId && ($0.id == rootId || $0.parentId == rootId)
                && messageSnapshotVersions.accepts($0.id, request: snapshotRequest) }
            for message in accepted {
                let saved = try Self.writeMessage(message, db: db)
                if saved.parentId == rootId { replies.append(saved) }
            }
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [rootId]),
                  let parent = Self.messageRow(from: row),
                  PulseRemediationLogic.threadRootAvailable(parent, roomId: roomId, rootId: rootId) else {
                throw ThreadAccessError()
            }
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [Self.threadDenialKey(rootId)])
            let projected = try Self.projectCachedQuotes(replies, db: db)
            messageSnapshotVersions.note(accepted.map(\.id), request: snapshotRequest)
            return WireThreadPage(parent: parent, replies: projected)
        }
    }

    static func retiredDmKey(_ room:String)->String{"anuxeve-retired-dm:v1|"+room}
    private static func dmRetired(_ db:Database,_ room:String)throws->Bool{
        try String.fetchOne(db,sql:"SELECT json FROM wave7Cache WHERE key=?",arguments:[retiredDmKey(room)]) != nil
    }
    func isDmRetired(_ room:String)throws->Bool{try dbQueue.read{try Self.dmRetired($0,room)}}
    func retireDm(_ receipt:AnuxeveDmDeletion)throws{
        guard receipt.state=="deleted",composerOwner==nil || composerOwner==receipt.viewerId,let at=receipt.deletedAt else{throw CocoaError(.coderInvalidValue)}
        let room=receipt.conversationId
        try dbQueue.write{db in
            try db.execute(sql:"INSERT OR REPLACE INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?)",
                arguments:[Self.retiredDmKey(room),at,Int64(Date().timeIntervalSince1970*1000)])
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?",
                arguments: [Self.composerTreatmentKey(owner: receipt.viewerId, room: room)])
            // Classify legacy edits while their cached message still identifies the room.
            let editPrefix = "composer-local-edit:v1|\(receipt.viewerId)|"
            let detachedPrefix = "composer-detached:v1|\(receipt.viewerId)|"
            let recoveryDrafts = try Row.fetchAll(db, sql: """
                SELECT key,json FROM wave7Cache
                WHERE substr(key,1,length(?))=? OR substr(key,1,length(?))=?
                """, arguments: [editPrefix, editPrefix, detachedPrefix, detachedPrefix])
            for row in recoveryDrafts {
                let key: String = row["key"], json: String = row["json"]
                guard try Self.draftRecoveryRoom(db, key: key, json: json, owner: receipt.viewerId) == room else { continue }
                try acknowledgeRetiredDraftCheckpoint(db, scope: key)
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: [key])
            }
            try acknowledgeRetiredDraftCheckpoint(db, scope: room)
            try Self.purgeRetiredSavedIntents(db,owner:receipt.viewerId,room:room)
            for table in ["savedMessages","outbox","message","topics","draft","stagedAttachment","attachmentReceipt"]{
                try db.execute(sql:"DELETE FROM "+table+" WHERE conversationId=?",arguments:[room])
            }
            let attachmentPrefix = "thread-attachment:v1|\(room)|"
            try db.execute(sql: "DELETE FROM stagedAttachment WHERE substr(conversationId,1,length(?))=?",
                           arguments: [attachmentPrefix, attachmentPrefix])
            let draftRows=try String.fetchAll(db,sql:"SELECT conversationId FROM draft")
            for scope in draftRows where (try? PulseThreadDraft.scope(scope).room)==room{
                try acknowledgeRetiredDraftCheckpoint(db, scope: scope)
                try db.execute(sql:"DELETE FROM draft WHERE conversationId=?",arguments:[scope])
            }
            try db.execute(sql:"UPDATE recordingJournal SET cancelledAt=? WHERE conversationId=? AND cancelledAt IS NULL",arguments:[Date().timeIntervalSince1970,room])
            for prefix in [Self.composerPrefix(receipt.viewerId),Self.heldComposer(Self.composerPrefix(receipt.viewerId))]{
                var cursor=""
                while true{
                    let entries=try Row.fetchAll(db,sql:"SELECT key,json FROM wave7Cache WHERE substr(key,1,length(?))=? AND key>? ORDER BY key LIMIT 100",arguments:[prefix,prefix,cursor])
                    for entry in entries{
                        let key:String=entry["key"],json:String=entry["json"]
                        cursor=key
                        guard let value=try? Self.decodeComposer(json,key:key),value.owner==receipt.viewerId,value.conversationId==room else{continue}
                        try db.execute(sql:"DELETE FROM wave7Cache WHERE key IN (?,?)",arguments:[key,Self.composerHead(Self.composerKey(value))])
                    }
                    if entries.count<100{break}
                }
            }
            try Self.purgeRetiredSchedules(db, owner: receipt.viewerId, room: room)
            try db.execute(sql:"DELETE FROM conversation WHERE id=?",arguments:[room])
        }
    }
    // conversation cache
    func beginConversationSnapshot() -> UInt64 { inboxSnapshotCommits.begin() }
    func invalidateConversationSnapshots() { inboxSnapshotCommits.invalidate() }
    func ownsCommittedConversationSnapshot(_ request: UInt64) -> Bool { inboxSnapshotCommits.ownsCommit(request) }

    /// A late but valid reply may not replace newer confirmed rows. Return
    /// the actual stored IDs so the caller cannot display a retired room
    /// that was deliberately excluded by the database transaction.
    func commitConversationSnapshot(_ conversations: [PulseConversation], request: UInt64) throws -> Set<String>? {
        try inboxSnapshotCommits.commit(request) {
            try persistConversations(conversations, replacingSnapshot: true)
        }
    }

    public func upsert(conversations: [PulseConversation], replacingSnapshot: Bool = false) throws {
        try inboxSnapshotCommits.mutate {
            _ = try persistConversations(conversations, replacingSnapshot: replacingSnapshot)
        }
    }

    private func persistConversations(_ conversations: [PulseConversation], replacingSnapshot: Bool) throws -> Set<String> {
        try dbQueue.write { db in
            if replacingSnapshot { try db.execute(sql: "DELETE FROM conversation") }
            var accepted = Set<String>()
            for c in conversations {
                if try Self.dmRetired(db,c.id){continue}
                try db.execute(
                    sql: """
                    INSERT INTO conversation (id, kind, title, lastMessagePreview, lastActivityAt,
                                              unreadCount, isPinned, isMuted, isArchived, wireJson)
                    VALUES (:id, :kind, :title, :preview, :activity, :unread, :pinned, :muted, :archived, :wire)
                    ON CONFLICT(id) DO UPDATE SET
                      kind=:kind, title=:title, lastMessagePreview=:preview, lastActivityAt=:activity,
                      unreadCount=:unread, isPinned=:pinned, isMuted=:muted, isArchived=:archived, wireJson=:wire
                    """,
                    arguments: [
                        "id": c.id, "kind": String(describing: c.kind), "title": c.title,
                        "preview": c.lastMessagePreview, "activity": c.lastActivityAt,
                        "unread": c.unreadCount, "pinned": c.isPinned, "muted": c.isMuted,
                        "archived": c.isArchived, "wire": c.wireJson,
                    ],
                )
                accepted.insert(c.id)
            }
            return accepted
        }
    }

    public func observeConversations() -> DatabasePublishers.Value<[PulseConversation]> {
        ValueObservation.tracking { db in
            try PulseConversationRow.fetchAll(db)
        }
        .map { rows in rows.map { $0.toDomain() } }
        .publisher(in: dbQueue)
    }

    /// One-shot sync read of the cached conversations (tests + Chats seed).
    public func cachedConversations() throws -> [PulseConversation] {
        try dbQueue.read { db in
            try PulseConversationRow.fetchAll(db).map { $0.toDomain() }
        }
    }

    /// Indexed lookup for the active account's notification mute policy.
    public func cachedConversation(id: String) throws -> PulseConversation? {
        try dbQueue.read { db in
            try PulseConversationRow.fetchOne(db, key: id)?.toDomain()
        }
    }

    // message cache (N3-b - room offline-first seed; v3/v4 full fidelity)
    public func upsert(messages: [WireChatMessage]) throws {
        _ = try mergeMessages(messages)
    }

    /// Return the same privacy-preserving rows that committed, not stale HTTP inputs.
    public func mergeMessages(_ messages: [WireChatMessage], snapshotRequest: UInt64? = nil) throws -> [WireChatMessage] {
        try mergeRecoveryPage(messages, snapshotRequest: snapshotRequest)
    }

    // The continuation and the canonical rows commit in the same SQLite
    // transaction. A crash or rejected page must never advance the cursor.
    func mergeRecoveryPage(_ messages: [WireChatMessage], snapshotRequest: UInt64?,
                           checkpointKey: String? = nil, expectedCursor: String? = nil,
                           nextCursor: String? = nil, confirmingSendsFor owner: String? = nil,
                           onConfirmedSend: ((String, WireChatMessage) -> Void)? = nil) throws -> [WireChatMessage] {
        let (projected, confirmed) = try dbQueue.write { db -> ([WireChatMessage], [(String, WireChatMessage)]) in
            if let key = checkpointKey {
                let current = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key = ?", arguments: [key])
                guard current == expectedCursor else { throw CocoaError(.userCancelled) }
            }
            var committed: [WireChatMessage] = [], accepted: [String] = []
            for message in messages {
                if try Self.dmRetired(db,message.conversationId){continue}
                if messageSnapshotVersions.accepts(message.id, request: snapshotRequest) {
                    committed.append(try Self.writeMessage(message, db: db))
                    accepted.append(message.id)
                } else if let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [message.id]),
                          let current = Self.messageRow(from: row) {
                    committed.append(current) // the return value must not revive the rejected HTTP row
                }
            }
            // A later source in the same page may have revoked an earlier quote.
            let projected = try Self.projectCachedQuotes(committed, db: db)
            var confirmed: [(String, WireChatMessage)] = []
            if let owner, owner == composerOwner {
                let identities = Dictionary(messages.compactMap { message -> (String, WireChatMessage)? in
                    guard message.senderId == owner, message.sendClientId != nil,
                          !message.id.isEmpty, !message.id.hasPrefix("local_") else { return nil }
                    return (message.id, message)
                }, uniquingKeysWith: { first, _ in first })
                for message in projected where message.senderId == owner {
                    guard let received = identities[message.id], let clientId = received.sendClientId,
                          let outbox = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?", arguments: [clientId]),
                          outbox.conversationId == message.conversationId,
                          let localRow = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: ["local_" + clientId]),
                          let local = Self.messageRow(from: localRow), local.conversationId == outbox.conversationId,
                          local.senderId == owner else { continue }
                    let intent = PulseOutboxForward.decode(outbox.payloadJson)
                    // Only the dedicated receipt can settle a reviewed forward.
                    if intent?.reviewedSource != nil { continue }
                    if outbox.kind == PulseOutboxForward.maskedTextKind ||
                        intent?.kind == PulseOutboxForward.maskedTextKind || intent?.maskSessionId != nil || local.mask != nil {
                        // A reused operation ID alone never proves masked delivery.
                        guard let mask = local.mask, intent?.kind == PulseOutboxForward.maskedTextKind,
                              intent?.maskSessionId == mask.id, received.mask == mask, message.mask == mask,
                              received.anon == true, received.anonAlias == mask.alias else { continue }
                    } else if received.mask != nil || message.mask != nil {
                        continue
                    }
                    guard Self.matchesStructuredDelivery(intent: intent, local: local,
                                                          received: received, canonical: message,
                                                          fromSignedOwnerHistory: true) else { continue }
                    try Self.retireDeliveredOutbox(clientId: clientId, db: db)
                    confirmed.append((clientId, message))
                }
            }
            if let key = checkpointKey {
                if let next = nextCursor {
                    try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt",
                                   arguments: [key, next, Int64(Date().timeIntervalSince1970 * 1000)])
                } else {
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [key])
                }
            }
            messageSnapshotVersions.note(accepted, request: snapshotRequest)
            return (projected, confirmed)
        }
        for (clientId, message) in confirmed { onConfirmedSend?(clientId, message) }
        return projected
    }

    /// Resolve a previously accepted page again after an actor suspension. This
    /// never writes the old response back over a newer canonical cache commit.
    func currentMessageSnapshot(_ messages: [WireChatMessage]) throws -> [WireChatMessage] {
        try dbQueue.read { db in
            var known: [String: WireChatMessage] = [:]
            let ids = Array(Set(messages.map(\.id)))
            for start in stride(from: 0, to: ids.count, by: 400) {
                let part = Array(ids[start..<min(start + 400, ids.count)])
                let marks = Array(repeating: "?", count: part.count).joined(separator: ",")
                let rows = try Row.fetchAll(db, sql: "SELECT * FROM message WHERE id IN (\(marks))", arguments: StatementArguments(part))
                for row in rows { if let message = Self.messageRow(from: row) { known[message.id] = message } }
            }
            return messages.compactMap { known[$0.id] }
        }
    }

    /// Re-project only existing rows; never replace a paged river with a truncated cache window.
    public func projectCachedQuotes(_ messages: [WireChatMessage]) throws -> [WireChatMessage] {
        try dbQueue.read { db in try Self.projectCachedQuotes(messages, db: db) }
    }

    private static func projectCachedQuotes(_ messages: [WireChatMessage], db: Database) throws -> [WireChatMessage] {
        var known: [String: WireChatMessage] = [:]
        func load(_ ids: Set<String>) throws {
            let values = Array(ids.subtracting(Set(known.keys)))
            for start in stride(from: 0, to: values.count, by: 400) {
                let part = Array(values[start..<min(start + 400, values.count)])
                let placeholders = Array(repeating: "?", count: part.count).joined(separator: ",")
                let rows = try Row.fetchAll(db, sql: "SELECT * FROM message WHERE id IN (\(placeholders))", arguments: StatementArguments(part))
                for row in rows { if let message = Self.messageRow(from: row) { known[message.id] = message } }
            }
        }
        try load(Set(messages.flatMap { [$0.id] + [$0.replyTo?.id].compactMap { $0 } }))
        try load(Set(known.values.compactMap { $0.replyTo?.id }))
        try load(Set(known.values.compactMap { $0.parentId }))
        return PulseQuotePrivacy.project(messages, known: Array(known.values))
    }

    /// Bounded reverse dependency walk, in the SAME write transaction as the source.
    private static func repairCachedQuotes(db: Database, changedId: String?) throws {
        var after = ""
        while true {
            var arguments: StatementArguments = ["after": after]
            let affected: String
            if let changedId {
                affected = "AND (id = :changed OR replyToId = :changed OR replyToId IN (SELECT id FROM message WHERE parentId = :changed))"
                arguments += ["changed": changedId]
            } else { affected = "" }
            let rows = try Row.fetchAll(db, sql: "SELECT * FROM message WHERE replyToId IS NOT NULL AND id > :after \(affected) ORDER BY id LIMIT 200", arguments: arguments)
            guard let last = rows.last, let lastID: String = last["id"] else { break }
            let before = rows.compactMap(Self.messageRow(from:))
            let projected = try Self.projectCachedQuotes(before, db: db)
            for (old, safe) in zip(before, projected) where old.replyTo != safe.replyTo {
                try db.execute(sql: "UPDATE message SET wireJson = ? WHERE id = ?",
                    arguments: [String(decoding: try JSONEncoder().encode(safe), as: UTF8.self), safe.id])
            }
            after = lastID
        }
        // R44 section-5 "Uncached child-root provenance": quotes that learned
        // a sourceRootId (v2) pointing at a deleted root, when the quoted
        // child row itself is no longer cached. The join above cannot see
        // them, so revoke them directly from the learned provenance.
        if let changedId {
            var rootAfter = ""
            let pattern = "%\"sourceRootId\":\"" + changedId + "\"%"
            while true {
                let rows = try Row.fetchAll(db, sql: "SELECT id, wireJson FROM message WHERE replyToId IS NOT NULL AND id > :after AND wireJson LIKE :pattern ORDER BY id LIMIT 200",
                                            arguments: ["after": rootAfter, "pattern": pattern])
                guard let last = rows.last, let lastID: String = last["id"] else { break }
                for row in rows {
                    guard let id: String = row["id"], let wire: String = row["wireJson"],
                          var message = try? JSONDecoder().decode(WireChatMessage.self, from: Data(wire.utf8)),
                          var quote = message.replyTo else { continue }
                    guard quote.quoteVersion == 1, quote.deleted != true else { continue }
                    quote = WireReplySnippet(id: quote.id, content: "", senderName: "Unavailable message",
                                             deleted: true, quoteVersion: 1, expiresAt: quote.expiresAt,
                                             viewOnce: quote.viewOnce, sourceEditedAt: quote.sourceEditedAt,
                                             sourceRootId: quote.sourceRootId)
                    message.replyTo = quote
                    try db.execute(sql: "UPDATE message SET wireJson = ? WHERE id = ?",
                        arguments: [String(decoding: try JSONEncoder().encode(message), as: UTF8.self), id])
                }
                rootAfter = lastID
            }
        }
    }

    /// One message row → message table (INSERT … ON CONFLICT full overwrite:
    /// a fresh envelope row is AUTHORITATIVE - spec §0 - so every column,
    /// v1 through v4, lands in both the INSERT and the conflict SET clause).
    /// Shared by the bulk cache upsert and the saved-library sync.
    @discardableResult
    private static func writeMessage(_ incoming: WireChatMessage, db: Database) throws -> WireChatMessage {
        guard try !Self.dmRetired(db,incoming.conversationId) else{throw CocoaError(.userCancelled)}
        let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [incoming.id])
        let current = row.flatMap { Self.messageRow(from: $0) }
        var m = PulseMessageMerge.merge(current, incoming: incoming)
        if let deleted: String = row?["deletedAt"], !deleted.isEmpty { m = m.deletedCopy() }
        if let viewed: String = row?["viewedAt"] { m.viewedAt = viewed; m.viewOnce = true }
        m = try Self.projectCachedQuotes([m], db: db).first ?? m
        try db.execute(
            sql: """
            INSERT INTO message (id, conversationId, authorId, authorName, kind, body,
                                 createdAt, replyToId, pinnedAt, parentId, imagePath,
                                 audioPath, durationMs, filePath, fileName, fileSize,
                                 editedAt, deletedAt, reactionsJson, senderColor,
                                 viewedAt, transcript, transcribedAt, pollJson,
                                 linkPreviewJson, topicId, payloadJson, translationsJson, wireJson, expiresAtEpoch)
            VALUES (:id, :conversationId, :authorId, :authorName, :kind, :body,
                    :createdAt, :replyToId, :pinnedAt, :parentId, :imagePath,
                    :audioPath, :durationMs, :filePath, :fileName, :fileSize,
                    :editedAt, :deletedAt, :reactionsJson, :senderColor,
                    :viewedAt, :transcript, :transcribedAt, :pollJson,
                    :linkPreviewJson, :topicId, :payloadJson, :translationsJson, :wireJson, :expiresAtEpoch)
            ON CONFLICT(id) DO UPDATE SET
              authorName=:authorName, kind=:kind, body=:body, pinnedAt=:pinnedAt, replyToId=:replyToId,
              parentId=:parentId, imagePath=:imagePath, audioPath=:audioPath,
              durationMs=:durationMs, filePath=:filePath, fileName=:fileName,
              fileSize=:fileSize, editedAt=:editedAt, deletedAt=:deletedAt,
              reactionsJson=:reactionsJson, senderColor=:senderColor,
              viewedAt=:viewedAt, transcript=:transcript, transcribedAt=:transcribedAt,
              pollJson=:pollJson, linkPreviewJson=:linkPreviewJson, topicId=:topicId,
              payloadJson=:payloadJson, translationsJson=:translationsJson,
              wireJson=:wireJson, expiresAtEpoch=:expiresAtEpoch
            """,
            arguments: [
                "id": m.id, "conversationId": m.conversationId, "authorId": m.senderId,
                "authorName": m.sender?.name ?? "", "kind": m.kind, "body": m.content,
                "createdAt": m.createdAt, "replyToId": m.replyTo?.id,
                "pinnedAt": m.pinnedAt, "parentId": m.parentId,
                "imagePath": m.imagePath, "audioPath": m.audioPath,
                "durationMs": m.durationMs, "filePath": m.filePath,
                "fileName": m.fileName, "fileSize": m.fileSize,
                "editedAt": m.editedAt, "deletedAt": m.deletedAt,
                "reactionsJson": Self.reactionsJsonData(m.reactions),
                "senderColor": m.sender?.color,
                "viewedAt": m.viewedAt, "transcript": m.transcript,
                "transcribedAt": m.transcribedAt,
                "pollJson": Self.pollJsonData(m.poll),
                "linkPreviewJson": Self.linkPreviewJsonData(m.linkPreview),
                "topicId": m.topicId,
                "payloadJson": m.payload,
                "translationsJson": Self.translationsJsonData(m.translations),
                "wireJson": String(decoding: try JSONEncoder().encode(m), as: UTF8.self),
                "expiresAtEpoch": PulseRemediationLogic.expiryEpoch(m.expiresAt),
            ],
        )
        try PulseStore.repairCachedQuotes(db: db, changedId: m.id)
        return try Self.projectCachedQuotes([m], db: db).first ?? m
    }

    private static func hasMaskRoomAccess(_ db: Database, room: String, viewer: String) throws -> Bool {
        guard try !Self.dmRetired(db, room),
              let row = try PulseConversationRow.fetchOne(db, key: room),
              let raw = row.wireJson,
              let conversation = try? JSONDecoder().decode(WireConversationSummary.self, from: Data(raw.utf8)),
              conversation.id == room, conversation.isGroup else { return false }
        return conversation.members.contains { $0.id == viewer }
    }

    func permitsMaskAttribution(room: String, viewer: String) throws -> Bool {
        guard composerOwner == viewer, room.hasPrefix("g_") else { return false }
        return try dbQueue.read { try Self.hasMaskRoomAccess($0, room: room, viewer: viewer) }
    }

    func observeMaskRoomAccess(room: String, viewer: String) -> DatabasePublishers.Value<Bool> {
        let ownsStore = composerOwner == viewer && room.hasPrefix("g_")
        return ValueObservation.tracking { db in
            guard ownsStore else { return false }
            return try Self.hasMaskRoomAccess(db, room: room, viewer: viewer)
        }.publisher(in: dbQueue)
    }

    /// Persist operation and optimistic bubble before any network I/O.
    public func enqueueMessage(_ message: WireChatMessage, clientId: String, envelope: PulseOutboxForward,
                               forwarding source: WireChatMessage? = nil) throws {
        _ = try enqueueMessage(message, clientId: clientId, envelope: envelope, consumingDraft: nil, forwarding: source)
    }

    @discardableResult
    func enqueueMessage(_ message: WireChatMessage, clientId: String, envelope: PulseOutboxForward,
                        consumingDraft token: PulseDraftConsumption? = nil, consumingStaged stagedSelectionId: String? = nil,
                        exactStagedAttachment:Bool = false, forwarding source: WireChatMessage? = nil,
                        reviewedThreadAttachmentRevision: Int? = nil,
                        validatingReply quoted: WireChatMessage? = nil) throws -> Bool {
        guard composerOwner == nil || composerOwner == message.senderId else { throw CocoaError(.coderInvalidValue) }
        guard let payload = PulseOutboxForward.encode(envelope) else { throw CocoaError(.coderInvalidValue) }
        if let token, token.storageIdentity != storageIdentity || token.conversationId != message.conversationId || token.parentId != message.parentId || token.parentId != envelope.parentId {
            throw CocoaError(.userCancelled)
        }
        let commit: (Bool) throws -> Void = { consume in
            try self.dbQueue.write { db in
                try Self.requireResolvedMaskStart(db, owner: message.senderId, room: message.conversationId)
                let isMasked = envelope.kind == PulseOutboxForward.maskedTextKind && envelope.maskSessionId != nil &&
                    envelope.maskSessionId == message.mask?.id && message.anon == true
                if !isMasked {
                    try Self.requireKnownOwnMaskResolvedForNamedSend(db, owner: message.senderId, room: message.conversationId)
                }
                let treatmentKey = Self.composerTreatmentKey(owner: message.senderId, room: message.conversationId)
                let marker: PulseComposerTreatment?
                if let token, token.parentId == nil { marker = try Self.composerTreatment(db, key: treatmentKey) }
                else { marker = nil }
                if marker != nil || token?.reviewedTreatmentID != nil {
                    guard consume, let marker, token?.reviewedTreatmentID == marker.id,
                          envelope.kind == "text", envelope.anon != true,
                          WireChatMessage.receiptBoundEffect(envelope.payload) == marker.effect else {
                        throw PulseAPIClient.Failure(kind: .validation,
                            message: "Review the saved interactive treatment first. Nothing was queued.")
                    }
                }
                if envelope.kind == "location", try Self.dmRetired(db, message.conversationId) { throw CocoaError(.userCancelled) }
                if let quoted {
                    guard quoted.id == envelope.replyToId, quoted.conversationId == message.conversationId,
                          !quoted.id.hasPrefix("local_"), let row = try Row.fetchOne(db,
                            sql: "SELECT * FROM message WHERE id=?", arguments: [quoted.id]),
                          let current = Self.messageRow(from: row), current.conversationId == message.conversationId,
                          current.topicId == envelope.topicId, current.deletedAt == nil, current.parentId == nil,
                          current.mask == nil, current.anon != true, PulseRemediationLogic.isAlive(current.expiresAt)
                    else { throw PulseAPIClient.Failure(kind: .validation, message: "The quoted message is no longer available. Your draft is kept.") }
                }
                var stagedSlot = message.conversationId
                if let revision = reviewedThreadAttachmentRevision {
                    guard let root = envelope.parentId, root == message.parentId, let stagedSelectionId, stagedSelectionId == clientId,
                          let bytes = envelope.uploadDataUrl, envelope.viewOnce != true, envelope.anon != true,
                          envelope.topicId == nil, envelope.replyToId == nil else { throw CocoaError(.userCancelled) }
                    stagedSlot = try Self.reviewedThreadSlot(room: message.conversationId, root: root)
                    try Self.requireReviewableThread(db, room: message.conversationId, root: root)
                    guard let row = try Row.fetchOne(db, sql: "SELECT \(Self.stagedColumns) FROM stagedAttachment WHERE conversationId=? AND selectionId=? AND createdAt>=?",
                        arguments: [stagedSlot, stagedSelectionId, Self.threadAttachmentCutoff]),
                          let staged = Self.stagedRow(row), staged.parentId == root, staged.kind == envelope.kind,
                          staged.dataUrl == bytes, staged.fileName == envelope.fileName, staged.fileSize == envelope.fileSize,
                          staged.durationMs == envelope.durationMs, !staged.anon, !staged.viewOnce, staged.replyToId == nil, staged.topicId == nil,
                          staged.revision == revision,
                          staged.caption.trimmingCharacters(in: .whitespacesAndNewlines) == message.content
                    else { throw CocoaError(.userCancelled) }
                } else if let _ = envelope.parentId, envelope.uploadDataUrl != nil {
                    throw CocoaError(.userCancelled)
                }
                if exactStagedAttachment || envelope.uploadDataUrl?.hasPrefix(AnuxeveGIF.prefix)==true {
                    // A stale review panel or a repeat Send cannot turn a
                    // consumed or changed attachment into a new delivery.
                    guard let bytes=envelope.uploadDataUrl, let stagedSelectionId, stagedSelectionId==clientId,
                          let row=try Row.fetchOne(db,sql:"SELECT \(Self.stagedColumns) FROM stagedAttachment WHERE conversationId=? AND selectionId=?",
                            arguments:[message.conversationId,stagedSelectionId]),
                          let stored=Self.stagedRow(row), stored.kind==envelope.kind,stored.dataUrl==bytes,stored.durationMs==envelope.durationMs,
                          stored.viewOnce == (envelope.viewOnce == true), !stored.anon, envelope.anon != true,
                          stored.topicId == envelope.topicId, stored.replyToId == envelope.replyToId,
                          stored.parentId == envelope.parentId,
                          stored.kind != "file" || (stored.fileName == envelope.fileName && stored.fileSize == envelope.fileSize),
                          (try? PulseTextDelivery.validatedContent(stored.caption, allowEmpty: true)) == message.content
                    else { throw CocoaError(.userCancelled) }
                    if stored.viewOnce {
                        // Match the explicitly reviewed ordinary photo and
                        // caption; a stale tap must not send it as an ordinary
                        // attachment or expose it through a different draft.
                        guard stored.kind == "image", !bytes.hasPrefix(AnuxeveGIF.prefix),
                              (try? PulseTextDelivery.validatedContent(stored.caption, allowEmpty: true)) == message.content
                        else { throw CocoaError(.userCancelled) }
                    }
                }
                if let source {
                    guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [source.id]),
                          let current = Self.messageRow(from: row), current.conversationId == source.conversationId,
                          current.deletedAt == nil, current.viewOnce != true,
                          PulseRemediationLogic.isAlive(current.expiresAt) else { throw ThreadAccessError() }
                    guard PulseForwardDelivery.matchesReviewedSource(source, current) else {
                        throw PulseAPIClient.Failure(kind: .validation, message: "The original message changed. Open it again before forwarding.")
                    }
                    if let owner = self.composerOwner {
                        for room in Set([source.conversationId, message.conversationId]) {
                            guard try !Self.dmRetired(db, room),
                                  let roomRow = try PulseConversationRow.fetchOne(db, key: room),
                                  let raw = roomRow.wireJson,
                                  let summary = try? JSONDecoder().decode(WireConversationSummary.self, from: Data(raw.utf8)),
                                  summary.id == room, summary.members.contains(where: { $0.id == owner }) else {
                                throw PulseAPIClient.Failure(kind: .forbidden, message: "Refresh the source and destination chats before forwarding.")
                            }
                        }
                    }
                    guard current.mask == nil else {
                        throw PulseAPIClient.Failure(kind: .forbidden,
                            message: "Masked messages stay in their original conversation.")
                    }
                    guard current.expiresAt == nil else {
                        throw PulseAPIClient.Failure(kind: .forbidden, message: "Disappearing messages stay in their original chat.")
                    }
                    if let root = current.parentId {
                        if try Self.threadIsDenied(db, rootId: root) { throw ThreadAccessError() }
                        guard let parent = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [root]),
                              let parentMessage = Self.messageRow(from: parent),
                              PulseRemediationLogic.threadRootAvailable(parentMessage, roomId: current.conversationId, rootId: root) else { throw ThreadAccessError() }
                        guard parentMessage.expiresAt == nil else {
                            throw PulseAPIClient.Failure(kind: .forbidden, message: "Replies to disappearing messages stay in their original chat.")
                        }
                    }
                }
                if let root = envelope.parentId {
                    if try Self.threadIsDenied(db, rootId: root) { throw ThreadAccessError() }
                    if envelope.kind == "text", let effect = WireChatMessage.receiptBoundEffect(envelope.payload),
                       ["magic", "explosive", "soundword", "whisperline", "emoji_pop"].contains(effect) {
                        // Same SQL transaction as enqueue/clear: no stale draft
                        // or withdrawn thread can turn a reviewed effect into a
                        // different action. A palette send consumes no draft.
                        guard message.parentId == root, envelope.topicId == nil, envelope.replyToId == nil,
                              envelope.anon != true,
                              (effect == "emoji_pop" ? token == nil : (token != nil && consume)) else {
                            throw PulseAPIClient.Failure(kind: .validation,
                                message: "Review the original thread reply again. Nothing was queued.")
                        }
                        try Self.requireReviewableThread(db, room: message.conversationId, root: root)
                    }
                    if envelope.uploadDataUrl != nil {
                        guard root == message.parentId, envelope.topicId == nil, envelope.replyToId == nil,
                              envelope.viewOnce != true, envelope.anon != true,
                              let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [root]),
                              let currentRoot = Self.messageRow(from: row),
                              PulseRemediationLogic.threadRootAvailable(currentRoot,
                                  roomId: message.conversationId, rootId: root) else { throw ThreadAccessError() }
                    }
                }
                try Self.writeMessage(message, db: db)
                try OutboxRow(id: nil, conversationId: message.conversationId, clientId: clientId,
                    content: message.content, kind: envelope.kind ?? "text", createdAt: PulseOutboxClock.now(),
                    attempts: 0, payloadJson: payload).insert(db)
                if let stagedSelectionId = stagedSelectionId {
                    // R42 - the staged selection's consume: the journal row is
                    // deleted and the outbox successor owns the same
                    // transaction, so no process death can leave the selection
                    // BOTH restorable and re-queued. The receipt records the
                    // consumption durably.
                    try db.execute(sql: "DELETE FROM stagedAttachment WHERE selectionId = ? AND conversationId = ?",
                        arguments: [stagedSelectionId, stagedSlot])
                    if reviewedThreadAttachmentRevision != nil, db.changesCount != 1 { throw CocoaError(.userCancelled) }
                    try db.execute(sql: "INSERT OR REPLACE INTO attachmentReceipt (selectionId, conversationId, outcome, consumedAt) VALUES (?,?,?,?)",
                        arguments: [clientId, message.conversationId,
                            reviewedThreadAttachmentRevision == nil ? "queued" : "thread-queued", Date().timeIntervalSince1970])
                }
                if consume, let token {
                    try self.writeDraftSnapshot(db, room: token.storageKey, text: "")
                    if marker != nil {
                        try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [treatmentKey])
                    }
                }
            }
        }
        if let token {
            return try draftFence.enqueue(token.storageKey, expected: token.revision, action: commit)
        }
        try commit(false)
        return false
    }

    /// Queue an explicitly reviewed set of ordinary photos all-or-none.
    /// Single attachments (including view-once and captions) keep their
    /// separate staged-selection receipt contract.
    func enqueueReviewedRoomPhotos(
        _ rows: [(message: WireChatMessage, clientId: String, envelope: PulseOutboxForward)],
        owner: String, room: String, topic: String?
    ) throws {
        guard !owner.isEmpty, !room.isEmpty, composerOwner == nil || composerOwner == owner,
              (2...6).contains(rows.count), Set(rows.map(\.clientId)).count == rows.count else {
            throw CocoaError(.coderInvalidValue)
        }
        let encoded = try rows.map { row -> (WireChatMessage, String, String) in
            guard row.message.id == "local_" + row.clientId, row.message.senderId == owner,
                  row.message.conversationId == room, row.message.kind == "image", row.message.content.isEmpty,
                  row.message.parentId == nil, row.message.replyTo == nil, row.message.topicId == topic,
                  row.message.viewOnce != true, row.message.anon != true,
                  row.envelope.kind == "image", row.envelope.parentId == nil, row.envelope.replyToId == nil,
                  row.envelope.anon != true, row.envelope.viewOnce != true, row.envelope.topicId == topic,
                  let bytes = row.envelope.uploadDataUrl, bytes.hasPrefix("data:image/jpeg;base64,"),
                  bytes.utf8.count <= 4_500_000, let payload = PulseOutboxForward.encode(row.envelope) else {
                throw CocoaError(.coderInvalidValue)
            }
            return (row.message, row.clientId, payload)
        }
        try dbQueue.write { db in
            try Self.requireResolvedMaskStart(db, owner: owner, room: room)
            try Self.requireKnownOwnMaskResolvedForNamedSend(db, owner: owner, room: room)
            guard try !Self.dmRetired(db, room),
                  try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM stagedAttachment WHERE conversationId = ?",
                    arguments: [room]) == 0 else {
                throw PulseAPIClient.Failure(kind: .validation,
                    message: "The chat changed or a single attachment is already staged. No photos were queued.")
            }
            for (message, clientId, payload) in encoded {
                try Self.writeMessage(message, db: db)
                try OutboxRow(id: nil, conversationId: room, clientId: clientId, content: "",
                    kind: "image", createdAt: PulseOutboxClock.now(), attempts: 0, payloadJson: payload).insert(db)
            }
        }
    }

    private static func writeAcknowledgedMessage(_ message: WireChatMessage, db: Database) throws -> WireChatMessage {
        let current = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [message.id]).flatMap(Self.messageRow(from:))
        return try Self.writeMessage(PulseMessageMerge.retainAcknowledgedReadState(current, incoming: message), db: db)
    }

    @discardableResult
    public func mergeMessageAcknowledgement(_ message: WireChatMessage) throws -> WireChatMessage {
        try dbQueue.write { db in
            let retained = try Self.writeAcknowledgedMessage(message, db: db)
            messageSnapshotVersions.note([message.id])
            return retained
        }
    }

    private static func matchesStructuredDelivery(intent: PulseOutboxForward?, local: WireChatMessage?,
                                                  received: WireChatMessage, canonical: WireChatMessage,
                                                  fromSignedOwnerHistory: Bool = false) -> Bool {
        if intent?.kind == "poll" || local?.kind == "poll" || received.kind == "poll" ||
            canonical.kind == "poll" || received.poll != nil || canonical.poll != nil {
            guard intent?.kind == "poll", let local, local.kind == "poll",
                  intent?.parentId == local.parentId, intent?.topicId == local.topicId,
                  let definition = WireChatMessage.receiptBoundPoll(intent?.payload),
                  WireChatMessage.receiptBoundPoll(local.payload) == definition,
                  local.content.trimmingCharacters(in: .whitespacesAndNewlines) == definition.question,
                  received.id == canonical.id, received.sendClientId.map({ "local_" + $0 }) == local.id else { return false }
            return [received, canonical].allSatisfy {
                $0.senderId == local.senderId && $0.conversationId == local.conversationId &&
                    $0.confirmsPoll(definition, parent: local.parentId, topic: local.topicId)
            }
        }
        if let file = intent, let parent = file.parentId, let kind = file.kind, ["image", "file", "audio"].contains(kind) {
            func media(_ image: String?, _ document: String?, _ audio: String?) -> String? {
                let path = kind == "image" ? image : (kind == "audio" ? audio : document)
                return path.map { $0.hasPrefix("/api/uploads/") ? String($0.dropFirst("/api/uploads/".count)) : $0 }
            }
            guard let local, local.parentId == parent, local.kind == file.kind,
                  received.id == canonical.id, received.sendClientId.map({ "local_" + $0 }) == local.id,
                  let path = media(file.imagePath, file.filePath, file.audioPath) else { return false }
            func matchesRoute(_ row: WireChatMessage) -> Bool {
                !row.id.isEmpty && !row.id.hasPrefix("local_") && row.parentId == parent &&
                    row.conversationId == local.conversationId && row.senderId == local.senderId
            }
            func matchesMedia(_ row: WireChatMessage) -> Bool {
                row.kind == file.kind && row.viewOnce != true && row.mask == nil && row.anon != true &&
                    media(row.imagePath, row.filePath, row.audioPath) == path &&
                    row.fileName == file.fileName && row.fileSize == file.fileSize && row.durationMs == file.durationMs
            }
            return matchesRoute(received) && matchesRoute(canonical) &&
                received.deletedAt == nil && matchesMedia(received) &&
                received.content == local.content.trimmingCharacters(in: .whitespacesAndNewlines) &&
                (canonical.deletedAt != nil || matchesMedia(canonical))
        }
        let queued = WireChatMessage.receiptBoundEffect(intent?.payload ?? local?.payload)
        let localEffect = WireChatMessage.receiptBoundEffect(local?.payload)
        if queued == nil && localEffect == nil && WireChatMessage.receiptBoundEffect(received.payload) == nil &&
            WireChatMessage.receiptBoundEffect(canonical.payload) == nil { return true }
        guard let queued, localEffect == queued, let local, received.id == canonical.id,
              !received.id.isEmpty, !received.id.hasPrefix("local_"),
              received.sendClientId.map({ "local_" + $0 }) == local.id else { return false }
        let originalText = local.content.trimmingCharacters(in: .whitespacesAndNewlines)
        let isThreadEffect = local.parentId != nil || intent?.parentId != nil
        if isThreadEffect {
            guard local.parentId != nil, intent?.parentId == local.parentId,
                  intent?.topicId == local.topicId, intent?.replyToId == local.replyTo?.id else { return false }
        }
        let exactTextAndRoute = isThreadEffect || ["magic", "whisperline", "soundword", "emoji_pop"].contains(queued)
        func matchesLiveReceipt(_ row: WireChatMessage) -> Bool {
            row.confirmsInteraction(queued) && row.conversationId == local.conversationId && row.senderId == local.senderId &&
                (queued != PulseEmojiBurstStyle.wire || row.content == originalText) &&
                (!exactTextAndRoute ||
                 (row.content == originalText && row.parentId == local.parentId && row.topicId == local.topicId)) &&
                (!isThreadEffect || row.replyTo?.id == local.replyTo?.id)
        }
        let liveReceipt = matchesLiveReceipt(received)
        if liveReceipt && matchesLiveReceipt(canonical) { return true }

        // A deletion/expiry projection no longer has its original body or
        // effect. It cannot prove a different send or override a live mismatch.
        // Only the exact accepted thread effect may retire its local operation.
        guard isThreadEffect, let root = local.parentId,
              ["magic", "explosive", "soundword", "whisperline", "emoji_pop"].contains(queued),
              intent?.kind == "text", WireChatMessage.receiptBoundEffect(intent?.payload) == queued,
              intent?.reviewedSource == nil, intent?.maskSessionId == nil, intent?.anon != true, intent?.viewOnce != true,
              local.kind == "text", local.topicId == nil, local.replyTo == nil,
              local.mask == nil, local.anon != true, local.viewOnce != true else { return false }
        func matchesNamedThread(_ row: WireChatMessage) -> Bool {
            row.id == received.id && row.createdAt == received.createdAt &&
                row.conversationId == local.conversationId && row.senderId == local.senderId &&
                row.kind == "text" && row.parentId == root && row.topicId == nil && row.replyTo == nil &&
                row.mask == nil && row.anon != true && row.viewOnce != true &&
                (row.sendClientId == nil || row.sendClientId == received.sendClientId)
        }
        func matchesTombstone(_ row: WireChatMessage) -> Bool {
            guard let deleted = row.deletedAt.flatMap(PulseFormat.date),
                  let created = PulseFormat.date(row.createdAt), deleted >= created else { return false }
            return matchesNamedThread(row) && row.payload == nil && (row.content.isEmpty || row.content == "Deleted message") &&
                row.imagePath == nil && row.audioPath == nil && row.filePath == nil &&
                row.fileName == nil && row.fileSize == nil && row.durationMs == nil &&
                row.poll == nil && row.linkPreview == nil
        }
        guard matchesTombstone(canonical) else { return false }
        // An exact live ACK may finish after a newer tombstone lands. A
        // tombstone-only proof is admitted only by the signed own-history
        // caller, with its exact sendClientId check above. Neither proves read.
        return (liveReceipt && matchesNamedThread(received)) ||
            (fromSignedOwnerHistory && matchesTombstone(received))
    }

    /// The acknowledgement is one SQLite transaction, never three independent writes.
    /// Return the committed row: a faster read receipt must survive UI delivery too.
    @discardableResult
    public func resolveDelivery(clientId: String, message: WireChatMessage, projection: UInt64? = nil) throws -> WireChatMessage {
        try dbQueue.write { db in
            let queued = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?", arguments: [clientId])
            let local = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: ["local_" + clientId])
                .flatMap(Self.messageRow(from:))
            guard queued.map({ $0.conversationId == message.conversationId }) ?? true,
                  composerOwner.map({ $0 == message.senderId }) ?? true,
                  message.sendClientId.map({ $0 == clientId }) ?? true else {
                throw PulseAPIClient.Failure(kind: .server, message: "Delivery was not confirmed for this room and send.")
            }
            let prior = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [message.id])
                .flatMap(Self.messageRow(from:))
            let retained: WireChatMessage
            if let projection, let prior, prior.conversationId == message.conversationId,
               prior.senderId == message.senderId, prior.mask == nil, message.mask == nil, message.deletedAt == nil,
               !messageSnapshotVersions.accepts(message.id, request: projection) {
                retained = prior  // a delayed send ACK can settle, but not revert a newer projection
            } else {
                retained = try Self.writeAcknowledgedMessage(message, db: db)
            }
            if queued != nil || local != nil {
                guard Self.matchesStructuredDelivery(intent: PulseOutboxForward.decode(queued?.payloadJson),
                                                      local: local, received: message, canonical: retained) else {
                    throw PulseAPIClient.Failure(kind: .server, message: "The saved message does not match the delivery receipt.")
                }
            }
            try Self.retireDeliveredOutbox(clientId: clientId, db: db)
            messageSnapshotVersions.note([message.id])
            return retained
        }
    }

    private static func originalMaskedEcho(_ db: Database, entry: OutboxRow, owner: String) throws -> WireChatMessage {
        let intent = PulseOutboxForward.decode(entry.payloadJson)
        guard entry.kind == PulseOutboxForward.maskedTextKind, intent?.kind == PulseOutboxForward.maskedTextKind,
              let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: ["local_" + entry.clientId]),
              let echo = Self.messageRow(from: row), let mask = echo.mask, intent?.maskSessionId == mask.id,
              echo.conversationId == entry.conversationId, echo.senderId == owner, echo.content == entry.content,
              echo.anon == true, echo.anonAlias == mask.alias, echo.deletedAt == nil else {
            throw CocoaError(.coderReadCorrupt)
        }
        return echo
    }

    func mayPostMaskedOutbox(_ entry: OutboxRow) throws -> Bool {
        guard let owner = composerOwner, entry.failureReason == nil else { return false }
        return try dbQueue.read { db in
            guard let current = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?",
                                                       arguments: [entry.clientId]), current == entry else { return false }
            _ = try Self.originalMaskedEcho(db, entry: current, owner: owner)
            return true
        }
    }

    func resolveMaskedDelivery(_ entry: OutboxRow, message: WireChatMessage) throws -> WireChatMessage? {
        guard let owner = composerOwner else { return nil }
        return try dbQueue.write { db in
            guard let current = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?",
                                                       arguments: [entry.clientId]), current == entry,
                  current.failureReason == nil else { return nil }
            let echo = try Self.originalMaskedEcho(db, entry: current, owner: owner)
            guard message.conversationId == echo.conversationId, message.senderId == owner,
                  message.sendClientId == entry.clientId, message.sendMaskSessionId == echo.mask?.id,
                  message.mask == echo.mask, message.anon == true, message.anonAlias == echo.mask?.alias,
                  !message.id.isEmpty, !message.id.hasPrefix("local_") else {
                throw PulseAPIClient.Failure(kind: .server, message: "Masked delivery was not confirmed.")
            }
            let retained = try Self.writeAcknowledgedMessage(message, db: db)
            try Self.retireDeliveredOutbox(clientId: entry.clientId, db: db)
            messageSnapshotVersions.note([message.id])
            return retained
        }
    }

    private static func retireDeliveredOutbox(clientId: String, db: Database) throws {
        try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + clientId])
        try db.execute(sql: "DELETE FROM outbox WHERE clientId = ?", arguments: [clientId])
        try db.execute(sql: "DELETE FROM attachmentReceipt WHERE selectionId = ? AND outcome = 'queued'", arguments: [clientId])
    }

    /// Apply the entire rail and explicit missing flags in one SQLite write.
    /// Older snapshots cannot unpin a newer local confirmation or event.
    func applyPinSnapshot(conversationId: String, messages: [WireChatMessage],
                          excluding changed: Set<String>, snapshotRequest: UInt64) throws
        -> (pins: [WireChatMessage], touched: [WireChatMessage]) {
        try dbQueue.write { db in
            guard try !Self.dmRetired(db, conversationId) else { throw CocoaError(.userCancelled) }
            let present = Set(messages.map(\.id))
            let pinSQL = "SELECT * FROM message WHERE conversationId = ? AND pinnedAt IS NOT NULL"
            let oldPins = try Row.fetchAll(db, sql: pinSQL, arguments: [conversationId])
            var touched: [WireChatMessage] = []
            func accepts(_ id: String) -> Bool {
                !changed.contains(id) && messageSnapshotVersions.accepts(id, request: snapshotRequest)
            }
            for row in oldPins {
                guard var message = Self.messageRow(from: row), !present.contains(message.id), accepts(message.id) else { continue }
                message.pinnedAt = nil
                message.pinnedBy = nil
                touched.append(try Self.writeMessage(message, db: db))
            }
            for message in messages where message.conversationId == conversationId && accepts(message.id) {
                touched.append(try Self.writeMessage(message, db: db))
            }
            let pins = try Row.fetchAll(db, sql: pinSQL, arguments: [conversationId]).compactMap(Self.messageRow(from:))
                .filter { $0.pinnedAt != nil && PulseRemediationLogic.isVisiblePreview($0) }
                .sorted { lhs, rhs in
                    let a = lhs.pinnedAt.flatMap(PulseFormat.date) ?? .distantPast
                    let b = rhs.pinnedAt.flatMap(PulseFormat.date) ?? .distantPast
                    return a == b ? lhs.id < rhs.id : a < b
                }
            let projected = try Self.projectCachedQuotes(touched, db: db)
            messageSnapshotVersions.note(touched.map(\.id), request: snapshotRequest)
            return (pins, projected)
        }
    }

    /// Local cache maintenance only; signed user actions use the reviewed variant.
    public func clearMessagePin(id: String) throws {
        try dbQueue.write { db in
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [id]),
                  var message = Self.messageRow(from: row) else { return }
            message.pinnedAt = nil; message.pinnedBy = nil
            try Self.writeMessage(message, db: db)
        }
    }

    func clearReviewedMessagePin(id: String, room: String, expectedPin: String, snapshotRequest: UInt64) throws -> Bool {
        try dbQueue.write { db in
            guard messageSnapshotVersions.accepts(id, request: snapshotRequest),
                  let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [id]),
                  var message = Self.messageRow(from: row), message.conversationId == room,
                  message.pinnedAt == expectedPin, message.deletedAt == nil else { return false }
            message.pinnedAt = nil
            message.pinnedBy = nil
            try Self.writeMessage(message, db: db)
            messageSnapshotVersions.note([id], request: snapshotRequest)
            return true
        }
    }

    public func deleteMessage(id: String) throws {
        // Section-5 provenance: a hard DELETE orphans the cached quotes
        // pointing at this row (their repair walk joins through the quoted
        // child). Route through the tombstone writer so repairCachedQuotes
        // runs in the same transaction instead of deleting under them.
        _ = try dbQueue.write { db in
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = :id", arguments: ["id": id]),
                  let message = Self.messageRow(from: row) else { return }
            try Self.writeMessage(message.deletedCopy(), db: db)
        }
    }

    /// Section-5 offline-revocation sweep: rooms that actually carry cached
    /// server rows (bounded, deterministic order) - the iOS counterpart of
    /// Android's conversationsWithServerRows.
    public func conversationIdsWithServerRows() throws -> [String] {
        try dbQueue.read { db in
            try String.fetchAll(db, sql: "SELECT DISTINCT conversationId FROM message WHERE substr(id, 1, 6) != 'local_' ORDER BY conversationId")
        }
    }

    // Do not derive the reconciliation floor from the latest 300 displayed
    // rows: older cached messages may have been edited/deleted while offline.
    func recoveryStart(conversationId: String, go: Bool = false) throws -> String? {
        try dbQueue.read { db in
            if go {
                // Go emits UTC RFC3339 with variable fractional precision.
                // A whole-second inclusive floor cannot skip a tied row.
                return try String.fetchOne(db, sql: "SELECT MIN(substr(createdAt,1,19)) || 'Z' FROM message WHERE conversationId = ? AND substr(id,1,6) != 'local_'", arguments: [conversationId])
            }
            return try String.fetchOne(db, sql: "SELECT createdAt FROM message WHERE conversationId = ? AND substr(id,1,6) != 'local_' ORDER BY createdAt,id LIMIT 1", arguments: [conversationId])
        }
    }

    func recoveryCheckpointKey(owner: String, gateway: String, conversationId: String) throws -> String {
        guard composerOwner == nil || composerOwner == owner, !owner.isEmpty else { throw CocoaError(.userCancelled) }
        let scope = [owner, gateway, conversationId].map { "\($0.utf8.count):\($0)" }.joined()
        return "message-recovery:v1|" + SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x", $0) }.joined()
    }

    public func messages(conversationId: String, limit: Int = 300, now: Date = Date()) throws -> [WireChatMessage] {
        let rows = try dbQueue.read { db in
            try Row.fetchAll(
                db,
                sql: "SELECT * FROM (SELECT * FROM message WHERE conversationId = :cid AND NOT EXISTS (SELECT 1 FROM outbox o WHERE message.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || message.parentId) AND (expiresAtEpoch IS NULL OR expiresAtEpoch > :now) ORDER BY createdAt DESC, id DESC LIMIT :limit) ORDER BY createdAt ASC, id ASC",
                arguments: ["cid": conversationId, "limit": limit, "now": now.timeIntervalSince1970],
            )
        }
        return rows.compactMap(Self.messageRow(from:))
    }

    /// Missing history is not a denial, but an expired or removed cached root is.
    func allowsKnownThreadRootForSend(roomId: String, rootId: String) throws -> Bool {
        try dbQueue.read { db in
            if try Self.threadIsDenied(db, rootId: rootId) { return false }
            guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [rootId]) else { return true }
            guard let root = Self.messageRow(from: row) else { return false }
            return PulseRemediationLogic.threadRootAvailable(root, roomId: roomId, rootId: rootId)
        }
    }

    /// One cached row by id (jump anchoring: a search hit that lands on a
    /// thread reply needs its parentId to target the river). nil = not cached.
    public func message(id: String, now: Date = Date()) throws -> WireChatMessage? {
        try dbQueue.read { db in
            try Row.fetchOne(
                db,
                sql: "SELECT * FROM message WHERE id = :id AND NOT EXISTS (SELECT 1 FROM outbox o WHERE message.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL) AND (expiresAtEpoch IS NULL OR expiresAtEpoch > :now)",
                arguments: ["id": id, "now": now.timeIntervalSince1970],
            )
            .flatMap(Self.messageRow(from:))
        }
    }

    /// Thread replies for one root, oldest → newest (v3 parentId column -
    /// replyToId keeps the inline-quote id and is never mixed in).
    public func messages(threadRootId: String, limit: Int = 300, now: Date = Date()) throws -> [WireChatMessage] {
        let rows = try dbQueue.read { db in
            try Row.fetchAll(
                db,
                sql: "SELECT * FROM (SELECT * FROM message WHERE parentId = :root AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || :root) AND (expiresAtEpoch IS NULL OR expiresAtEpoch > :now) ORDER BY createdAt DESC, id DESC LIMIT :limit) ORDER BY createdAt ASC, id ASC",
                arguments: ["root": threadRootId, "limit": limit, "now": now.timeIntervalSince1970],
            )
        }
        return rows.compactMap(Self.messageRow(from:))
    }

    /// Resolve an offline reply and its root from one read snapshot. A cached
    /// reply alone never proves its parent is still displayable.
    func cachedThreadTarget(roomId: String, rootId: String, targetId: String, now: Date = Date()) throws
        -> (parent: WireChatMessage, reply: WireChatMessage)? {
        try dbQueue.read { db in
            let rows = try Row.fetchAll(db, sql: """
                SELECT m.* FROM message m
                WHERE m.conversationId = :room AND m.id IN (:root, :target)
                  AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || :root)
                  AND NOT EXISTS (SELECT 1 FROM outbox o WHERE m.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)
                """, arguments: ["room": roomId, "root": rootId, "target": targetId])
            let messages = rows.compactMap(Self.messageRow(from:))
            guard let parent = messages.first(where: { $0.id == rootId }),
                  PulseRemediationLogic.threadRootAvailable(parent, roomId: roomId, rootId: rootId, now: now),
                  let reply = PulseThreadNavigation.target(in: messages, roomId: roomId, rootId: rootId, targetId: targetId, now: now)
            else { return nil }
            return (parent, reply)
        }
    }

    /// Keyset pages keep offline history reachable beyond the initial 300-row window.
    /// Cursor comes from raw rows (including local echoes), so tombstones, failed decode
    /// or a subsequently removed anchor cannot stall paging or skip timestamp ties.
    func cachedThreadPage(roomId: String, rootId: String, before: PulseCachedThreadCursor? = nil, after: PulseCachedThreadCursor? = nil,
                          limit: Int = 100, now: Date = Date()) throws -> PulseCachedThreadPage {
        if let before, before.roomId != roomId || before.rootId != rootId { throw CocoaError(.coderInvalidValue) }
        if let after, after.roomId != roomId || after.rootId != rootId { throw CocoaError(.coderInvalidValue) }
        if before != nil && after != nil { throw CocoaError(.coderInvalidValue) }
        let forward = after != nil
        let size = min(300, max(1, limit))
        return try dbQueue.read { db in
            let rows = try Row.fetchAll(db, sql: """
                SELECT reply.* FROM message reply
                JOIN message root ON root.id = reply.parentId AND root.conversationId = reply.conversationId
                WHERE reply.conversationId = :room AND reply.parentId = :root
                  AND root.parentId IS NULL AND substr(root.id, 1, 6) != 'local_'
                  AND root.deletedAt IS NULL AND (root.expiresAtEpoch IS NULL OR root.expiresAtEpoch > :now)
                  AND (reply.expiresAtEpoch IS NULL OR reply.expiresAtEpoch > :now)
                  AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || :root)
                  AND NOT EXISTS (SELECT 1 FROM outbox o WHERE reply.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)
                  AND (:beforeCreated IS NULL OR reply.createdAt < :beforeCreated
                       OR (reply.createdAt = :beforeCreated AND reply.id < :beforeId))
                  AND (:afterCreated IS NULL OR reply.createdAt > :afterCreated
                       OR (reply.createdAt = :afterCreated AND reply.id > :afterId))
                ORDER BY reply.createdAt \(forward ? "ASC" : "DESC"), reply.id \(forward ? "ASC" : "DESC") LIMIT :limit
                """, arguments: ["room": roomId, "root": rootId, "now": now.timeIntervalSince1970,
                    "beforeCreated": before?.createdAt, "beforeId": before?.id,
                    "afterCreated": after?.createdAt, "afterId": after?.id, "limit": size + 1])
            let selected = Array(rows.prefix(size))
            let ordered = forward ? selected : Array(selected.reversed())
            func cursor(_ row: Row?) -> PulseCachedThreadCursor? {
                row.map { PulseCachedThreadCursor(roomId: roomId, rootId: rootId, createdAt: $0["createdAt"], id: $0["id"]) }
            }
            return PulseCachedThreadPage(messages: ordered.compactMap(Self.messageRow(from:)),
                cursor: cursor(ordered.first), hasMore: rows.count > size, newerCursor: cursor(ordered.last))
        }
    }

    /// Reply counts per cached thread root - one query powers every river
    /// "N replies" chip (no per-thread COUNT round-trips).
    public func threadReplyCounts(now: Date = Date()) throws -> [String: Int] {
        try dbQueue.read { db in
            var counts: [String: Int] = [:]
            let rows = try Row.fetchAll(
                db,
                sql: "SELECT parentId, COUNT(*) AS replyCount FROM message WHERE parentId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || message.parentId) AND deletedAt IS NULL AND (expiresAtEpoch IS NULL OR expiresAtEpoch > :now) GROUP BY parentId",
                arguments: ["now": now.timeIntervalSince1970],
            )
            for row in rows {
                if let root: String = row["parentId"] {
                    let count: Int = row["replyCount"] ?? 0
                    counts[root] = count
                }
            }
            return counts
        }
    }

    func observeThreadReplyCounts(conversationId: String) -> DatabasePublishers.Value<ThreadReplyCountSnapshot> {
        ValueObservation.tracking { db in
            try Self.threadReplyCountSnapshot(db, conversationId: conversationId, now: Date())
        }.publisher(in: dbQueue)
    }

    func threadReplyCountSnapshot(conversationId: String, now: Date = Date()) throws -> ThreadReplyCountSnapshot {
        try dbQueue.read { try Self.threadReplyCountSnapshot($0, conversationId: conversationId, now: now) }
    }

    private static func threadReplyCountSnapshot(_ db: Database, conversationId: String, now: Date) throws -> ThreadReplyCountSnapshot {
        let rows = try Row.fetchAll(db, sql: """
            SELECT reply.parentId, COUNT(*) AS replyCount,
                   MIN(reply.expiresAtEpoch) AS replyExpiry, root.expiresAtEpoch AS rootExpiry
            FROM message reply JOIN message root ON root.id = reply.parentId AND root.conversationId = reply.conversationId
            WHERE reply.conversationId = :room AND root.parentId IS NULL AND substr(root.id, 1, 6) != 'local_'
              AND NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || root.id)
              AND root.deletedAt IS NULL AND (root.expiresAtEpoch IS NULL OR root.expiresAtEpoch > :now)
              AND reply.deletedAt IS NULL AND (reply.expiresAtEpoch IS NULL OR reply.expiresAtEpoch > :now)
              AND NOT EXISTS (SELECT 1 FROM outbox o WHERE reply.id = 'local_' || o.clientId AND o.failureReason IS NOT NULL)
            GROUP BY reply.parentId, root.expiresAtEpoch
            """, arguments: ["room": conversationId, "now": now.timeIntervalSince1970])
        var snapshot = ThreadReplyCountSnapshot()
        for row in rows {
            let root: String = row["parentId"]
            let count: Int = row["replyCount"]
            snapshot.counts[root] = count
            let replyExpiry: Double? = row["replyExpiry"], rootExpiry: Double? = row["rootExpiry"]
            if let earliest = [replyExpiry, rootExpiry].compactMap({ $0 }).min() {
                let deadline = Date(timeIntervalSince1970: earliest)
                snapshot.nextExpiry = min(snapshot.nextExpiry ?? deadline, deadline)
            }
        }
        return snapshot
    }

    /// Full authoritative envelope for new rows; column fallback only for
    /// legacy local operations preserved by the privacy-cache migration.
    private static func messageRow(from row: Row) -> WireChatMessage? {
        if let wire: String = row["wireJson"] {
            // Corrupt full envelopes must not fall back to missing privacy flags.
            return (try? JSONDecoder().decode(WireChatMessage.self, from: Data(wire.utf8)))
                .map { incoming in
                    var safe = PulseMessageMerge.merge(nil, incoming: incoming, fromTrustedCache: true)
                    // Legacy column-only terminal writes must also constrain
                    // dependent quotes, not just the next write of this source.
                    if let deleted: String = row["deletedAt"], !deleted.isEmpty { safe = safe.deletedCopy() }
                    if let viewed: String = row["viewedAt"] { safe.viewOnce = true; safe.viewedAt = viewed }
                    return safe
                }
        }
        guard let id: String = row["id"],
              let conversationId: String = row["conversationId"],
              let authorId: String = row["authorId"],
              let kind: String = row["kind"],
              let body: String = row["body"],
              let createdAt: String = row["createdAt"] else { return nil }
        let authorName: String? = row["authorName"]
        let pinnedAt: String? = row["pinnedAt"]
        let parentId: String? = row["parentId"]
        let imagePath: String? = row["imagePath"]
        let audioPath: String? = row["audioPath"]
        let durationMs: Double? = row["durationMs"]
        let filePath: String? = row["filePath"]
        let fileName: String? = row["fileName"]
        let fileSize: Int? = row["fileSize"]
        let editedAt: String? = row["editedAt"]
        let deletedAt: String? = row["deletedAt"]
        let senderColor: String? = row["senderColor"]
        let decodedReactions = Self.reactions(fromJson: row["reactionsJson"])
        let viewedAt: String? = row["viewedAt"]
        let transcript: String? = row["transcript"]
        let transcribedAt: String? = row["transcribedAt"]
        let topicId: String? = row["topicId"]
        let decodedPoll = Self.poll(fromJson: row["pollJson"])
        let decodedLinkPreview = Self.linkPreview(fromJson: row["linkPreviewJson"])
        return PulseMessageMerge.merge(nil, incoming: WireChatMessage(
            id: id, conversationId: conversationId, senderId: authorId,
            content: body, kind: kind, createdAt: createdAt,
            editedAt: editedAt, deletedAt: deletedAt,
            sender: authorName.map {
                WireSender(id: authorId, name: $0, username: nil, color: senderColor, avatar: nil)
            },
            reactions: decodedReactions.isEmpty ? nil : decodedReactions, replyTo: nil, parentId: parentId,
            imagePath: imagePath, audioPath: audioPath, durationMs: durationMs,
            filePath: filePath, fileName: fileName, fileSize: fileSize,
            pinnedAt: pinnedAt, viewOnce: nil, anon: nil, anonAlias: nil,
            viewedAt: viewedAt, viewedBy: nil, transcript: transcript,
            transcribedAt: transcribedAt, topicId: topicId, linkUrl: nil,
            linkPreview: decodedLinkPreview, poll: decodedPoll,
            payload: row["payloadJson"],
            translations: Self.translations(fromJson: row["translationsJson"]),
        ))
    }

    // reactionsJson codec (v3 cache column ⇄ grouped wire reactions)

    /// [WireReactionGroup] → column text ("[]" for nil/empty - the v3 column
    /// default keeps NOT NULL satisfied for rows written before a reaction).
    static func reactionsJsonData(_ groups: [WireReactionGroup]?) -> String {
        guard let groups, !groups.isEmpty,
              let data = try? JSONEncoder().encode(groups) else { return "[]" }
        return String(data: data, encoding: .utf8) ?? "[]"
    }

    /// Column text → [WireReactionGroup]; anything unreadable is an empty
    /// list (a corrupt cache row must never crash the read path).
    static func reactions(fromJson json: String?) -> [WireReactionGroup] {
        guard let json, !json.isEmpty, let data = json.data(using: .utf8) else { return [] }
        return (try? JSONDecoder().decode([WireReactionGroup].self, from: data)) ?? []
    }

    // poll/linkPreviewJson codecs (v4 cache columns ⇄ wire cards)

    /// WirePoll → column text; nil poll → NULL (the v4 column is nullable,
    /// unlike the NOT-NULL reactionsJson v3 default - no card, no bytes).
    static func pollJsonData(_ poll: WirePoll?) -> String? {
        guard let poll, let data = try? JSONEncoder().encode(poll) else { return nil }
        return String(data: data, encoding: .utf8)
    }

    /// Column text → WirePoll; anything unreadable is nil (a corrupt cache
    /// row must never crash the read path).
    static func poll(fromJson json: String?) -> WirePoll? {
        guard let json, !json.isEmpty, let data = json.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode(WirePoll.self, from: data)
    }

    /// WireLinkPreview → column text; nil preview → NULL.
    static func linkPreviewJsonData(_ preview: WireLinkPreview?) -> String? {
        guard let preview, let data = try? JSONEncoder().encode(preview) else { return nil }
        return String(data: data, encoding: .utf8)
    }

    /// Column text → WireLinkPreview; corrupt rows degrade to nil.
    static func linkPreview(fromJson json: String?) -> WireLinkPreview? {
        guard let json, !json.isEmpty, let data = json.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode(WireLinkPreview.self, from: data)
    }

    // translationsJson codec (v8 cache column ⇄ wire translations)

    /// [WireTranslation] → column text; nil/empty → NULL (no card, no bytes).
    static func translationsJsonData(_ translations: [WireTranslation]?) -> String? {
        guard let translations, !translations.isEmpty,
              let data = try? JSONEncoder().encode(translations) else { return nil }
        return String(data: data, encoding: .utf8)
    }

    /// Column text → [WireTranslation]; corrupt rows degrade to nil.
    static func translations(fromJson json: String?) -> [WireTranslation]? {
        guard let json, !json.isEmpty, let data = json.data(using: .utf8) else { return nil }
        return try? JSONDecoder().decode([WireTranslation].self, from: data)
    }

    // topics cache (W2-DATA-B - Zulip-style sub-streams)

    /// Server topics page → cache, one atomic transaction: prune rows the
    /// server no longer returns (a topic deleted by another member must not
    /// haunt the rail), then upsert the page. General is never a row.
    public func upsert(topics: [WireTopic], conversationId: String) throws {
        try dbQueue.write { db in
            let keepIds = Set(topics.map(\.id))
            let existing = try String.fetchAll(
                db,
                sql: "SELECT id FROM topics WHERE conversationId = :cid",
                arguments: ["cid": conversationId],
            )
            for staleId in existing where !keepIds.contains(staleId) {
                try db.execute(sql: "DELETE FROM topics WHERE id = :id", arguments: ["id": staleId])
            }
            for topic in topics {
                try db.execute(
                    sql: """
                    INSERT INTO topics (id, conversationId, name, emoji, lastMessageAt, messageCount, unreadCount, readStateJson)
                    VALUES (:id, :cid, :name, :emoji, :lastMessageAt, :messageCount, :unreadCount, :readStateJson)
                    ON CONFLICT(id) DO UPDATE SET
                      conversationId=:cid, name=:name, emoji=:emoji,
                      lastMessageAt=:lastMessageAt, messageCount=:messageCount, unreadCount=:unreadCount, readStateJson=:readStateJson
                    """,
                    arguments: [
                        "id": topic.id, "cid": conversationId, "name": topic.name,
                        "emoji": topic.emoji ?? "chat", "lastMessageAt": topic.lastMessageAt,
                        "messageCount": topic.messageCount ?? 0, "unreadCount": topic.unreadCount,
                        "readStateJson": String(decoding: try JSONEncoder().encode(topic), as: UTF8.self),
                    ],
                )
            }
        }
    }

    func removeTopicFromRail(_ topicId: String, conversationId: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM topics WHERE id = ? AND conversationId = ?",
                           arguments: [topicId, conversationId])
        }
    }

    /// Cached topics for one room, newest activity first (server ORDER BY).
    public func topics(conversationId: String) throws -> [WireTopic] {
        try dbQueue.read { db in
            let rows = try Row.fetchAll(
                db,
                sql: "SELECT * FROM topics WHERE conversationId = :cid ORDER BY lastMessageAt DESC",
                arguments: ["cid": conversationId],
            )
            return rows.compactMap(Self.topicRow(from:))
        }
    }

    private static func topicRow(from row: Row) -> WireTopic? {
        guard let id: String = row["id"],
              let name: String = row["name"] else { return nil }
        if let raw: String = row["readStateJson"],
           let topic = try? JSONDecoder().decode(WireTopic.self, from: Data(raw.utf8)), topic.id == id {
            // JSON adds read metadata; normalized structural SQL fields remain
            // authoritative (including the existing nil-emoji -> chat default).
            return WireTopic(canRetire: topic.canRetire, unreadCount: topic.unreadCount, firstUnreadMessageId: topic.firstUnreadMessageId,
                unreadExpirations: topic.unreadExpirations, id: id, name: name,
                emoji: row["emoji"], lastMessageAt: row["lastMessageAt"], messageCount: row["messageCount"])
                .removingExpiredUnread()
        }
        let emoji: String? = row["emoji"]
        let lastMessageAt: String? = row["lastMessageAt"]
        let messageCount: Int? = row["messageCount"]
        return WireTopic(unreadCount: row["unreadCount"], id: id, name: name, emoji: emoji, lastMessageAt: lastMessageAt, messageCount: messageCount)
    }

    // saved library cache (W2-DATA-B - GET /users/{id}/saved mirror)

    /// Saved-library sync: upserts every item's message row (full fidelity,
    /// shared writer) AND its savedMessages marker (savedAt ISO from wire).
    public func upsert(savedItems: [WireSavedItem], replacingSnapshot: Bool = false, preservingMessageIds: Set<String> = [], snapshotRequest: UInt64? = nil, savedOwner: String? = nil, savedSnapshot: UInt64? = nil, trustedRootPolicy: Bool = false) throws {
        try dbQueue.write { db in
            if replacingSnapshot { try db.execute(sql: "DELETE FROM savedMessages") }
            var accepted: [String] = []
            for item in savedItems {
                if try Self.dmRetired(db, item.message.conversationId) { continue }
                if trustedRootPolicy {
                    guard item.message.canUseSavedLibrary else { continue }
                    if let parent = item.message.parentId {
                        try Self.savedMetadata(db, key:"saved-root-policy:v1|\(item.message.id)", json:parent)
                    }
                }
                if !preservingMessageIds.contains(item.message.id), messageSnapshotVersions.accepts(item.message.id, request: snapshotRequest) {
                    try Self.writeMessage(item.message, db: db)
                    accepted.append(item.message.id)
                }
                if let owner = savedOwner, let revision = item.revision {
                    let state = WireSavedStateReceipt(savedReceiptVersion: 2, userId: owner, messageId: item.message.id,
                        saved: true, savedAt: item.savedAt, revision: revision, visible: true)
                    try state.validate(owner: owner, id: item.message.id)
                    try mergeSavedState(state, db: db, snapshot: savedSnapshot ?? beginSavedSnapshot())
                    continue
                }
                guard savedSnapshotVersions.accepts(item.message.id, request: savedSnapshot) else { continue }
                if let owner = savedOwner {
                    if let revision = item.revision { try Self.savedMetadata(db, key: Self.savedVersionKey(owner,item.message.id), json: revision) }
                    if try Self.savedPending(db, owner: owner, id: item.message.id) { continue }
                }
                savedSnapshotVersions.note([item.message.id], request: savedSnapshot)
                try db.execute(
                    sql: """
                    INSERT INTO savedMessages (messageId, conversationId, savedAt)
                    VALUES (:mid, :cid, :savedAt)
                    ON CONFLICT(messageId) DO UPDATE SET
                      conversationId=:cid, savedAt=:savedAt
                    """,
                    arguments: [
                        "mid": item.message.id, "cid": item.message.conversationId,
                        "savedAt": item.savedAt,
                    ],
                )
            }
            messageSnapshotVersions.note(accepted, request: snapshotRequest)
        }
    }

    /// Keeps only the given saved rows - paired with upsert(savedItems:) to
    /// make a full server-list refresh also prune what was unsaved elsewhere.
    public func replaceSaved(messageIds: [String]) throws {
        try dbQueue.write { db in
            let keepIds = Set(messageIds)
            let existing = try String.fetchAll(db, sql: "SELECT messageId FROM savedMessages")
            for staleId in existing where !keepIds.contains(staleId) {
                try db.execute(sql: "DELETE FROM savedMessages WHERE messageId = :id", arguments: ["id": staleId])
            }
        }
    }

    /// Offline read path for the saved library. Missing conversation metadata
    /// remains unknown; the saved message body is still usable without a feed fetch.
    public func cachedSavedItems(now: Date = Date()) throws -> [WireSavedItem] {
        try dbQueue.read { db in try Self.savedItems(in: db, now: now) }
    }

    public func observeSavedItems() -> DatabasePublishers.Value<[WireSavedItem]> {
        ValueObservation.tracking { db in try Self.savedItems(in: db, now: Date()) }.publisher(in: dbQueue)
    }

    func cachedSavedPage(ids: [String]? = nil, now: Date = Date()) throws -> [WireSavedItem] {
        try dbQueue.read { db in try Self.savedItems(in: db, now: now, selectedIds: ids, limit: 100) }
    }
    func observeSavedPage(ids: [String]?) -> DatabasePublishers.Value<[WireSavedItem]> {
        ValueObservation.tracking { db in try Self.savedItems(in: db, now: Date(), selectedIds: ids, limit: 100) }.publisher(in: dbQueue)
    }

    private static func savedItems(in db: Database, now: Date, selectedIds: [String]? = nil, limit: Int = -1) throws -> [WireSavedItem] {
        var arguments: StatementArguments = ["now": now.timeIntervalSince1970, "pageLimit": limit]
        let selection: String
        if let ids = selectedIds {
            selection = ids.isEmpty ? " AND 0" : " AND s.messageId IN (\(Array(repeating: "?", count: ids.count).joined(separator: ",")))"
            arguments += StatementArguments(ids)
        } else { selection = "" }
        return try Row.fetchAll(db, sql: """
            SELECT m.*, s.savedAt AS savedStamp, c.title AS savedConversationName,
                   c.kind AS savedConversationKind, p.expiresAtEpoch AS savedRootExpiry
            FROM savedMessages s JOIN message m ON m.id = s.messageId
            LEFT JOIN conversation c ON c.id = s.conversationId
            LEFT JOIN message p ON p.id = m.parentId
            WHERE NOT EXISTS (SELECT 1 FROM wave7Cache a WHERE a.key = 'thread-access-denied:v1|' || m.parentId)
              AND (m.parentId IS NULL OR (p.id IS NULL AND EXISTS(
                    SELECT 1 FROM wave7Cache a WHERE a.key='saved-root-policy:v1|' || m.id AND a.json=m.parentId
                  )) OR (p.conversationId = m.conversationId AND p.parentId IS NULL AND p.deletedAt IS NULL
                    AND p.expiresAtEpoch IS NULL))
              AND m.deletedAt IS NULL AND (m.expiresAtEpoch IS NULL OR m.expiresAtEpoch > :now)
            \(selection)
            ORDER BY s.savedAt DESC, s.messageId DESC LIMIT :pageLimit
            """, arguments: arguments).compactMap { row in
                guard var message = Self.messageRow(from: row), message.canUseSavedLibrary,
                      let savedAt: String = row["savedStamp"] else { return nil }
                // Preview deadline only; leave the canonical reply expiry untouched.
                if let rootExpiry: Double = row["savedRootExpiry"],
                   (message.expiresAt.flatMap(PulseFormat.date)?.timeIntervalSince1970 ?? .infinity) > rootExpiry {
                    message.expiresAt = ISO8601DateFormatter().string(from: Date(timeIntervalSince1970: rootExpiry))
                }
                let kind: String? = row["savedConversationKind"]
                return WireSavedItem(
                    savedAt: savedAt,
                    conversation: WireSavedConversation(
                        id: message.conversationId,
                        isGroup: kind.map { $0 != "DM" },
                        name: row["savedConversationName"]
                    ),
                    message: message
                )
            }
    }

    /// Every currently-saved message id (row-check + dock badge source).
    public func savedIds() throws -> Set<String> {
        var ids = Set<String>()
        var cursor: String?
        repeat {
            let page = try cachedSavedOfflinePage(owner: "local-id-index", cursor: cursor)
            ids.formUnion(page.items.map { $0.message.id }); cursor = page.nextCursor
        } while cursor != nil
        return ids
    }

    /// Unsave one message locally (row action "Unsave").
    public func deleteSaved(messageId: String) throws {
        _ = try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM savedMessages WHERE messageId = :id", arguments: ["id": messageId])
        }
    }

    /// Patches the cached voice-note row with a transcription verdict
    /// (POST …/transcribe) - the transcript strip renders without a refetch.
    public func updateTranscription(messageId: String, transcript: String, transcribedAt: String) throws {
        _ = try dbQueue.write { db in
            try db.execute(
                sql: "UPDATE message SET transcript = :transcript, transcribedAt = :at, wireJson = CASE WHEN wireJson IS NOT NULL THEN json_set(wireJson, '$.transcript', :transcript, '$.transcribedAt', :at) END WHERE id = :id",
                arguments: ["transcript": transcript, "at": transcribedAt, "id": messageId],
            )
        }
    }

    // outbox (Wave 0 - queued sends, web pulse-outbox parity)

    /// Appends one queued send (clientId dedupes; UNIQUE constraint drops
    /// double-enqueues exactly like the web store's `some(q.clientId === …)`).
    /// `payloadJson` carries the queued FORWARD envelope (D28) - plain sends
    /// leave it nil.
    public func appendOutbox(conversationId: String, clientId: String, content: String, kind: String = "text", payloadJson: String? = nil) throws {
        let row = OutboxRow(
            id: nil,
            conversationId: conversationId,
            clientId: clientId,
            content: content,
            kind: kind,
            createdAt: PulseOutboxClock.now(),
            attempts: 0,
            payloadJson: payloadJson,
        )
        try dbQueue.write { db in
            if let existing = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?", arguments: [clientId]) {
                guard existing.conversationId == conversationId, existing.content == content,
                      existing.kind == kind, existing.payloadJson == payloadJson else { throw CocoaError(.coderInvalidValue) }
                return
            }
            if let composerOwner {
                try Self.requireResolvedMaskStart(db, owner: composerOwner, room: conversationId)
                if kind != PulseOutboxForward.maskedTextKind {
                    try Self.requireKnownOwnMaskResolvedForNamedSend(db, owner: composerOwner, room: conversationId)
                }
            }
            try row.insert(db)
        }
    }

    /// Commit a notification reply as pending or held in ONE transaction. A
    /// held reply never exposes an intermediate pending row to the flusher.
    /// Return the committed pending state; no fallible post-commit read should
    /// tell the OS a saved reply failed. Never overwrite the composer draft.
    func persistNotificationReply(conversationId: String, clientId: String, content: String, reason: String?) throws -> Bool {
        let proposed = OutboxRow(id: nil, conversationId: conversationId, clientId: clientId,
            content: content, kind: "text", createdAt: PulseOutboxClock.now(), attempts: 0, failureReason: reason)
        return try dbQueue.write { db in
            if let existing = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?", arguments: [clientId]) {
                guard existing.conversationId == conversationId, existing.content == content,
                      existing.kind == "text", existing.payloadJson == nil else {
                    throw CocoaError(.coderInvalidValue)
                }
                return existing.failureReason == nil
            }
            var row = proposed
            if row.failureReason == nil, let composerOwner,
               try Self.hasKnownOwnMaskHold(db, owner: composerOwner, room: conversationId) {
                row.failureReason = Self.knownOwnMaskHoldMessage
            }
            try row.insert(db)
            return row.failureReason == nil
        }
    }

    /// Observe this account's rejected intents, scoped by both room and retained routing envelope.
    public func observeFailedThreadReplies(conversationId: String, rootId: String) -> DatabasePublishers.Value<[OutboxRow]> {
        ValueObservation.tracking { db in
            try OutboxRow.fetchAll(db, sql: "SELECT * FROM outbox WHERE conversationId = ? AND failureReason IS NOT NULL ORDER BY id ASC",
                arguments: [conversationId]).filter { PulseOutboxForward.decode($0.payloadJson)?.parentId == rootId }
        }.publisher(in: dbQueue)
    }

    /// The user confirms discarding a rejected intent, not a subsequently retried send.
    public func discardFailedThreadReply(clientId: String, conversationId: String, rootId: String) throws -> Bool {
        try dbQueue.write { db in
            guard let row = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ? AND conversationId = ? AND failureReason IS NOT NULL",
                arguments: [clientId, conversationId]), PulseOutboxForward.decode(row.payloadJson)?.parentId == rootId else { return false }
            try db.execute(sql: "DELETE FROM outbox WHERE clientId = ?", arguments: [clientId])
            try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + clientId])
            return true
        }
    }

    /// Room chrome needs counts, never another chat's rows, message text or media blobs.
    func observeRoomQueueCounts(_ room: String) -> DatabasePublishers.Value<RoomQueueCounts> {
        ValueObservation.tracking { db in
            let row = try Row.fetchOne(db, sql: """
                SELECT count(*) AS total, count(failureReason) AS rejected FROM outbox WHERE conversationId=?
                """, arguments: [room])
            let total: Int = row?["total"] ?? 0
            let rejected: Int = row?["rejected"] ?? 0
            return RoomQueueCounts(waiting: total - rejected, rejected: rejected)
        }.publisher(in: dbQueue)
    }

    /// Bounded metadata-only projection. A file's retained payload may contain
    /// megabytes of local bytes; never decode it to draw a status row.
    func observeRoomQueuePage(_ room: String, limit: Int) -> DatabasePublishers.Value<[RoomQueueStamp]> {
        ValueObservation.tracking { db in
            try RoomQueueStamp.fetchAll(db, sql: """
                SELECT id, clientId, kind, createdAt, failureReason IS NOT NULL AS rejected,
                       (kind='text' AND failureReason IS NOT NULL AND
                        (payloadJson IS NULL OR payloadJson IN (?,?,?))) AS plainReview
                FROM outbox WHERE conversationId=? ORDER BY (failureReason IS NOT NULL) DESC, id ASC LIMIT ?
                """, arguments: [RoomQueueStamp.simpleKind, RoomQueueStamp.simpleNamed, RoomQueueStamp.namedSimple, room, max(1,min(limit,200))])
        }.publisher(in: dbQueue)
    }

    func rejectedOutboxRow(_ clientId: String, room: String?) throws -> OutboxRow? {
        try dbQueue.read { db in
            if let room {
                return try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId=? AND conversationId=? AND failureReason IS NOT NULL",
                    arguments: [clientId,room])
            }
            return try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId=? AND failureReason IS NOT NULL",
                arguments: [clientId])
        }
    }

    /// Queue snapshot - FIFO drain order (oldest first).
    public func outboxAll() throws -> [OutboxRow] {
        try dbQueue.read { db in
            try OutboxRow.fetchAll(db, sql: "SELECT * FROM outbox ORDER BY id ASC")
        }
    }

    /// Failed intent remains recoverable, but is never automatically re-posted.
    public func outboxPending() throws -> [OutboxRow] {
        try dbQueue.read { db in
            try OutboxRow.fetchAll(db, sql: "SELECT * FROM outbox WHERE failureReason IS NULL ORDER BY id ASC")
        }
    }

    /// Apply room exclusions in SQLite before LIMIT, not to a truncated FIFO snapshot.
    public func nextPendingOutbox(excludingConversations: Set<String>) throws -> OutboxRow? {
        let rooms = excludingConversations.sorted()
        let placeholders = Array(repeating: "?", count: rooms.count).joined(separator: ",")
        let exclusion = rooms.isEmpty ? "" : " AND conversationId NOT IN (\(placeholders))"
        let maskExclusion = composerOwner == nil ? "" :
            " AND NOT EXISTS (SELECT 1 FROM wave7Cache journal WHERE journal.key = ? || outbox.conversationId)"
        let bindings = rooms + (composerOwner.map { [Self.pendingMaskStartPrefix(owner: $0)] } ?? [])
        return try dbQueue.read { db in
            try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE failureReason IS NULL" + exclusion + maskExclusion +
                " AND NOT EXISTS (SELECT 1 FROM outbox earlier WHERE earlier.conversationId = outbox.conversationId AND earlier.failureReason IS NULL AND earlier.id < outbox.id) ORDER BY attempts ASC, id ASC LIMIT 1",
                arguments: StatementArguments(bindings))
        }
    }

    /// Unreadable storage is not an empty queue. Callers must keep recovery alive.
    public func countPendingOutbox() throws -> Int {
        try dbQueue.read { db in
            try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM outbox WHERE failureReason IS NULL") ?? 0
        }
    }

    /// Do not touch the composer. Retract the pending echo atomically.
    /// A Mask echo is hidden by the timeline query but kept as the reviewed
    /// persona for retry and reconnect settlement. A racing delivery stays won.
    @discardableResult
    public func rejectOutbox(clientId: String, reason: String) throws -> Bool {
        try dbQueue.write { db in
            guard let entry = try OutboxRow.fetchOne(db,
                sql: "SELECT * FROM outbox WHERE clientId = ? AND failureReason IS NULL",
                arguments: [clientId]) else { return false }
            let intent = PulseOutboxForward.decode(entry.payloadJson)
            let keepsMaskEcho = entry.kind == PulseOutboxForward.maskedTextKind ||
                intent?.kind == PulseOutboxForward.maskedTextKind || intent?.maskSessionId != nil
            try db.execute(sql: "UPDATE outbox SET failureReason = ? WHERE clientId = ? AND failureReason IS NULL",
                arguments: [reason, clientId])
            let changed = db.changesCount > 0
            if changed && !keepsMaskEcho {
                try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + clientId])
            }
            return changed
        }
    }

    /// Retain the upload receipt before the message POST. Never resurrect a discarded send.
    public func recordOutboxUpload(clientId: String, envelope: PulseOutboxForward) throws -> Bool {
        guard envelope.uploadDataUrl == nil, let payload = PulseOutboxForward.encode(envelope) else {
            throw CocoaError(.coderInvalidValue)
        }
        return try dbQueue.write { db in
            try db.execute(sql: "UPDATE outbox SET payloadJson = ? WHERE clientId = ? AND failureReason IS NULL",
                           arguments: [payload, clientId])
            return db.changesCount > 0
        }
    }

    /// Explicit retry keeps the original identity and metadata, including upload receipt.
    public func retryOutbox(clientId: String, message: WireChatMessage, threadRootId: String? = nil, expected: OutboxRow? = nil) throws -> Bool {
        guard message.id == "local_" + clientId else { throw CocoaError(.coderInvalidValue) }
        if let threadRootId, message.parentId != threadRootId { return false }
        return try dbQueue.write { db in
            try Self.requireResolvedMaskStart(db, owner: message.senderId, room: message.conversationId)
            guard let retained = try OutboxRow.fetchOne(db,
                sql: "SELECT * FROM outbox WHERE clientId = ? AND conversationId = ? AND failureReason IS NOT NULL",
                arguments: [clientId, message.conversationId]) else { return false }
            if let expected, retained != expected { return false }
            if retained.content.utf16.count > 2000,
               retained.failureReason?.hasPrefix("Reply exceeds 2000 characters.") == true ||
               retained.failureReason == "Unlock Pulse before retrying this reply." {
                return false
            }
            let intent = PulseOutboxForward.decode(retained.payloadJson)
            if retained.kind == PulseOutboxForward.maskedTextKind || intent?.kind == PulseOutboxForward.maskedTextKind ||
                intent?.maskSessionId != nil || message.mask != nil {
                guard threadRootId == nil, let owner = composerOwner, message.senderId == owner else { return false }
                // Do not replace the original optimistic mask with the named retry preview.
                _ = try Self.originalMaskedEcho(db, entry: retained, owner: owner)
                try db.execute(sql: "UPDATE outbox SET failureReason = NULL, attempts = 0 WHERE clientId = ?",
                               arguments: [clientId])
                return db.changesCount == 1
            }
            try Self.requireKnownOwnMaskResolvedForNamedSend(db, owner: message.senderId, room: message.conversationId)
            if let rootId = message.parentId {
                guard try !Self.threadIsDenied(db, rootId: rootId), message.parentId == rootId,
                      intent?.parentId == rootId,
                      let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [rootId]),
                      let root = Self.messageRow(from: row),
                      PulseRemediationLogic.threadRootAvailable(root, roomId: message.conversationId, rootId: rootId) else { return false }
            }
            try db.execute(sql: "UPDATE outbox SET failureReason = NULL, attempts = 0 WHERE clientId = ? AND conversationId = ? AND failureReason IS NOT NULL",
                           arguments: [clientId, message.conversationId])
            guard db.changesCount > 0 else { return false }
            try Self.writeMessage(message, db: db)
            return true
        }
    }

    public func isPendingOutbox(clientId: String) throws -> Bool {
        try dbQueue.read { db in
            try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM outbox WHERE clientId = ? AND failureReason IS NULL",
                arguments: [clientId]) == 1
        }
    }

    /// A stale failed-send row must not discard an operation retried since display.
    func discardOutboxIfUnchanged(_ expected: OutboxRow) throws -> Bool {
        try dbQueue.write { db in
            guard let current = try OutboxRow.fetchOne(db, sql: "SELECT * FROM outbox WHERE clientId = ?", arguments: [expected.clientId]),
                  current.conversationId == expected.conversationId, current.createdAt == expected.createdAt,
                  current.failureReason == expected.failureReason else { return false }
            try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + expected.clientId])
            try db.execute(sql: "DELETE FROM outbox WHERE clientId = ?", arguments: [expected.clientId])
            return true
        }
    }

    /// Upgrade cleanup is bounded and uses exact original cached source proof.
    /// An unrelated, missing or moved source is never guessed to be timed.
    func discardKnownDisappearingForwards() throws {
        guard let owner = composerOwner, !owner.isEmpty else { return }
        try dbQueue.write { db in
            let forwards = try OutboxRow.fetchAll(db, sql: """
                SELECT o.* FROM outbox o JOIN message m ON m.id='local_'||o.clientId
                WHERE m.authorId=? AND m.conversationId=o.conversationId AND o.payloadJson LIKE '%"reviewedSource"%'
                ORDER BY o.id LIMIT 300
                """, arguments: [owner])
            func message(_ id: String) throws -> WireChatMessage? {
                guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id=?", arguments: [id]) else { return nil }
                return Self.messageRow(from: row)
            }
            for entry in forwards {
                guard let review = PulseOutboxForward.decode(entry.payloadJson)?.reviewedSource,
                      let original = try message(review.messageId), original.conversationId == review.roomId,
                      original.parentId == review.parentId else { continue }
                let root = try review.parentId.flatMap { try message($0) }
                guard original.expiresAt != nil || (root?.conversationId == review.roomId && root?.expiresAt != nil) else { continue }
                try db.execute(sql: "DELETE FROM outbox WHERE clientId=?", arguments: [entry.clientId])
                try db.execute(sql: "DELETE FROM message WHERE id=?", arguments: ["local_" + entry.clientId])
            }
        }
    }

    public func deleteOutbox(id: Int64) throws {
        try dbQueue.write { db in
            if let clientId = try String.fetchOne(db, sql: "SELECT clientId FROM outbox WHERE id = ?", arguments: [id]) {
                try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + clientId])
                try db.execute(sql: "DELETE FROM outbox WHERE id = ?", arguments: [id])
                // R42 - a user-discarded entry drops its consumption receipt too.
                try db.execute(sql: "DELETE FROM attachmentReceipt WHERE selectionId = ?", arguments: [clientId])
            }
        }
    }

    public func deleteOutbox(clientId: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM message WHERE id = ?", arguments: ["local_" + clientId])
            try db.execute(sql: "DELETE FROM outbox WHERE clientId = ?", arguments: [clientId])
            // R42 - a user-discarded entry drops its consumption receipt too.
            try db.execute(sql: "DELETE FROM attachmentReceipt WHERE selectionId = ?", arguments: [clientId])
        }
    }

    // MARK: - R42 staged attachment selections + consumption receipts

    /// A staged (picked, not yet sent) attachment selection. Persisted the
    /// moment its bytes are prepared, so a process death between picking and
    /// sending restores the selection instead of losing it.
    public struct StagedAttachmentRow: Equatable, Sendable {
        public let selectionId: String
        public let conversationId: String
        public let kind: String            // "image" | "file" | "audio"
        public let dataUrl: String
        public var caption: String
        public var viewOnce: Bool
        public var fileName: String?
        public var fileSize: Int?
        public var durationMs: Double?
        public var replyToId: String?
        public var parentId: String?
        public var topicId: String?
        public var anon: Bool
        public var revision: Int

        public init(selectionId: String, conversationId: String, kind: String, dataUrl: String,
                    caption: String = "", viewOnce: Bool = false, fileName: String? = nil, fileSize: Int? = nil,
                    durationMs: Double? = nil, replyToId: String? = nil, parentId: String? = nil,
                    topicId: String? = nil, anon: Bool = false, revision: Int = 0) {
            self.selectionId = selectionId
            self.conversationId = conversationId
            self.kind = kind
            self.dataUrl = dataUrl
            self.caption = caption
            self.viewOnce = viewOnce
            self.fileName = fileName
            self.fileSize = fileSize
            self.durationMs = durationMs
            self.replyToId = replyToId
            self.parentId = parentId
            self.topicId = topicId
            self.anon = anon
            self.revision = revision
        }
    }

    private static let reviewedThreadPrefix = "thread-attachment:v1|"
    private static var threadAttachmentCutoff: TimeInterval { Date().addingTimeInterval(-7 * 24 * 3600).timeIntervalSince1970 }

    private static func reviewedThreadSlot(room: String, root: String) throws -> String {
        let pattern = "^[A-Za-z0-9_-]{1,128}$"
        guard room.range(of: pattern, options: .regularExpression) == room.startIndex..<room.endIndex,
              root.range(of: pattern, options: .regularExpression) == root.startIndex..<root.endIndex,
              !root.hasPrefix("local_")
        else { throw CocoaError(.coderInvalidValue) }
        return reviewedThreadPrefix + room + "|" + root
    }

    private static func requireReviewableThread(_ db: Database, room: String, root: String) throws {
        if try dmRetired(db, room) { throw ThreadAccessError() }
        if try threadIsDenied(db, rootId: root) { throw ThreadAccessError() }
        guard let row = try Row.fetchOne(db, sql: "SELECT * FROM message WHERE id = ?", arguments: [root]),
              let message = Self.messageRow(from: row),
              PulseRemediationLogic.threadRootAvailable(message, roomId: room, rootId: root) else { throw ThreadAccessError() }
    }

    func stageReviewedThreadAttachment(_ staged: StagedAttachmentRow, room: String, root: String) throws {
        let slot = try Self.reviewedThreadSlot(room: room, root: root)
        let limit = staged.kind == "file" ? 14_000_000 : 4_500_128
        guard staged.parentId == root, staged.conversationId == room, ["image", "file", "audio"].contains(staged.kind),
              UUID(uuidString: staged.selectionId) != nil, staged.dataUrl.hasPrefix("data:"),
              staged.dataUrl.utf8.count <= limit, staged.replyToId == nil, staged.topicId == nil,
              !staged.anon, !staged.viewOnce, staged.revision == 0 else {
            throw CocoaError(.coderInvalidValue)
        }
        try dbQueue.write { db in
            try Self.requireReviewableThread(db, room: room, root: root)
            let consumed = try Bool.fetchOne(db, sql: "SELECT EXISTS(SELECT 1 FROM attachmentReceipt WHERE selectionId=? UNION ALL SELECT 1 FROM outbox WHERE clientId=?)",
                                             arguments: [staged.selectionId, staged.selectionId]) ?? false
            guard !consumed else { throw CocoaError(.userCancelled) }
            let prefix = Self.reviewedThreadPrefix
            try db.execute(sql: "DELETE FROM attachmentReceipt WHERE outcome IN ('thread-queued','thread-discarded') AND consumedAt<?",
                           arguments: [Self.threadAttachmentCutoff])
            try db.execute(sql: "DELETE FROM stagedAttachment WHERE substr(conversationId,1,length(?))=? AND createdAt<?",
                           arguments: [prefix, prefix, Self.threadAttachmentCutoff])
            let count = try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM stagedAttachment WHERE substr(conversationId,1,length(?))=?",
                                        arguments: [prefix, prefix]) ?? 0
            guard count < 12 else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Review or discard one of your saved thread attachments first.")
            }
            try db.execute(sql: """
                INSERT INTO stagedAttachment (\(Self.stagedColumns),createdAt)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(conversationId) DO NOTHING
                """, arguments: [staged.selectionId, slot, staged.kind, staged.dataUrl, "",
                    false, staged.fileName, staged.fileSize, staged.durationMs, nil, root, nil, false, 0, Date().timeIntervalSince1970])
            guard db.changesCount == 1 else { throw CocoaError(.userCancelled) }
        }
    }

    func loadReviewedThreadAttachment(room: String, root: String) throws -> StagedAttachmentRow? {
        let slot = try Self.reviewedThreadSlot(room: room, root: root)
        return try dbQueue.read { db in
            try Self.requireReviewableThread(db, room: room, root: root)
            return try Row.fetchOne(db, sql: "SELECT \(Self.stagedColumns) FROM stagedAttachment WHERE conversationId=? AND parentId=? AND createdAt>=?",
                                    arguments: [slot, root, Self.threadAttachmentCutoff]).flatMap(Self.stagedRow)
        }
    }

    func editReviewedThreadAttachment(room: String, root: String, selection: String, caption: String, revision: Int) throws {
        let slot = try Self.reviewedThreadSlot(room: room, root: root)
        guard caption.utf16.count <= 2000, revision > 0 else { throw CocoaError(.coderInvalidValue) }
        try dbQueue.write { db in
            try Self.requireReviewableThread(db, room: room, root: root)
            try db.execute(sql: "UPDATE stagedAttachment SET caption=?,revision=? WHERE conversationId=? AND selectionId=? AND parentId=? AND revision=? AND createdAt>=?",
                           arguments: [caption, revision, slot, selection, root, revision - 1, Self.threadAttachmentCutoff])
            guard db.changesCount == 1 else { throw CocoaError(.userCancelled) }
        }
    }

    func discardReviewedThreadAttachment(room: String, root: String, selection: String, revision: Int) throws {
        let slot = try Self.reviewedThreadSlot(room: room, root: root)
        try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM stagedAttachment WHERE conversationId=? AND selectionId=? AND parentId=? AND revision=?",
                           arguments: [slot, selection, root, revision])
            guard db.changesCount == 1 else { throw CocoaError(.userCancelled) }
            try db.execute(sql: "INSERT OR IGNORE INTO attachmentReceipt (selectionId,conversationId,outcome,consumedAt) VALUES (?,?,?,?)",
                           arguments: [selection, room, "thread-discarded", Date().timeIntervalSince1970])
        }
    }

    private static let stagedColumns = "selectionId, conversationId, kind, dataUrl, caption, viewOnce, fileName, fileSize, durationMs, replyToId, parentId, topicId, anon, revision"

    private static func stagedRow(_ row: Row) -> StagedAttachmentRow? {
        guard let selectionId: String = row["selectionId"],
              let conversationId: String = row["conversationId"],
              let kind: String = row["kind"],
              let dataUrl: String = row["dataUrl"] else { return nil }
        let caption: String? = row["caption"]
        let viewOnce: Bool? = row["viewOnce"]
        let fileName: String? = row["fileName"]
        let fileSize: Int? = row["fileSize"]
        let durationMs: Double? = row["durationMs"]
        let replyToId: String? = row["replyToId"]
        let parentId: String? = row["parentId"]
        let topicId: String? = row["topicId"]
        let anon: Bool? = row["anon"]
        let revision: Int? = row["revision"]
        return StagedAttachmentRow(
            selectionId: selectionId, conversationId: conversationId, kind: kind, dataUrl: dataUrl,
            caption: caption ?? "", viewOnce: viewOnce ?? false,
            fileName: fileName, fileSize: fileSize, durationMs: durationMs,
            replyToId: replyToId, parentId: parentId, topicId: topicId,
            anon: anon ?? false, revision: revision ?? 0)
    }

    /// One staged selection per room: a newer stage replaces an older one's
    /// metadata (the older selection was never sent; the replacement wins).
    public func stageAttachment(_ staged: StagedAttachmentRow) throws {
        try dbQueue.write { db in
            guard try !Self.dmRetired(db,staged.conversationId) else{throw CocoaError(.userCancelled)}
            try db.execute(sql: """
                INSERT INTO stagedAttachment (\(Self.stagedColumns), createdAt)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(conversationId) DO UPDATE SET
                    selectionId=excluded.selectionId, kind=excluded.kind, dataUrl=excluded.dataUrl,
                    caption=excluded.caption, viewOnce=excluded.viewOnce, fileName=excluded.fileName,
                    fileSize=excluded.fileSize, durationMs=excluded.durationMs, replyToId=excluded.replyToId,
                    parentId=excluded.parentId, topicId=excluded.topicId, anon=excluded.anon,
                    revision=excluded.revision, createdAt=(SELECT createdAt FROM stagedAttachment WHERE conversationId = excluded.conversationId)
                """, arguments: [staged.selectionId, staged.conversationId, staged.kind, staged.dataUrl,
                    staged.caption, staged.viewOnce, staged.fileName, staged.fileSize, staged.durationMs,
                    staged.replyToId, staged.parentId, staged.topicId, staged.anon, staged.revision,
                    Date().timeIntervalSince1970])
        }
    }

    /// Opening a new picker never silently replaces an attachment staged
    /// by another surface or restored from a previous session.
    @discardableResult
    func stageAttachmentIfVacant(_ staged: StagedAttachmentRow) throws -> Bool {
        try dbQueue.write { db in
            guard try !Self.dmRetired(db,staged.conversationId) else{throw CocoaError(.userCancelled)}
            try db.execute(sql: """
                INSERT INTO stagedAttachment (\(Self.stagedColumns), createdAt)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(conversationId) DO NOTHING
                """, arguments: [staged.selectionId, staged.conversationId, staged.kind, staged.dataUrl,
                    staged.caption, staged.viewOnce, staged.fileName, staged.fileSize, staged.durationMs,
                    staged.replyToId, staged.parentId, staged.topicId, staged.anon, staged.revision,
                    Date().timeIntervalSince1970])
            return db.changesCount == 1
        }
    }

    /// Caption + view-once edits persist (monotonic revision), so a process
    /// death mid-caption restores the typed text.
    public func editStagedAttachment(selectionId: String, caption: String, viewOnce: Bool) throws {
        try dbQueue.write { db in
            try db.execute(sql: "UPDATE stagedAttachment SET caption = ?, viewOnce = ?, revision = revision + 1 WHERE selectionId = ?",
                arguments: [caption, viewOnce, selectionId])
        }
    }

    public func loadStagedAttachment(conversationId: String) throws -> StagedAttachmentRow? {
        try dbQueue.read { db in
            try Row.fetchOne(db, sql: "SELECT \(Self.stagedColumns) FROM stagedAttachment WHERE conversationId = ?",
                arguments: [conversationId]).flatMap(Self.stagedRow)
        }
    }

    /// The user's discard is a durable consumption receipt: one transaction
    /// removes the staged row and records that this selection can never be
    /// silently resurrected by a stale restore.
    public func discardStagedAttachment(conversationId: String, selectionId: String) throws {
        try dbQueue.write { db in
            let matched = try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM stagedAttachment WHERE conversationId = ? AND selectionId = ?",
                arguments: [conversationId, selectionId]) ?? 0
            guard matched > 0 else { return }
            try db.execute(sql: "DELETE FROM stagedAttachment WHERE selectionId = ?", arguments: [selectionId])
            try db.execute(sql: "INSERT OR REPLACE INTO attachmentReceipt (selectionId, conversationId, outcome, consumedAt) VALUES (?,?,?,?)",
                arguments: [selectionId, conversationId, "discarded", Date().timeIntervalSince1970])
        }
    }

    /// The recorded consumption outcome for a selection ("queued" | "discarded"),
    /// or nil when no receipt exists. Read API for verification surfaces.
    public func attachmentReceiptOutcome(selectionId: String) throws -> String? {
        try dbQueue.read { db in
            let outcome: String? = try String.fetchOne(db,
                sql: "SELECT outcome FROM attachmentReceipt WHERE selectionId = ?", arguments: [selectionId])
            return outcome
        }
    }

    // MARK: - R42 recording journal (interrupted-recording reconstruction)

    private static let roomRecordingProcess = UUID()

    struct RecordedRoomRoute: Codable, Equatable, Sendable {
        let namespace: String
        let room: String
        let process: UUID
        let topic: String?
        let reply: String?
    }

    private static func roomRecordingKey(_ id: String) -> String { "room-recording-route:v1|" + id }

    /// Reject any path other than the exact file allocated by the microphone
    /// in the app's private temporary directory. Resolve before comparing.
    static func reviewedRecordingFile(id: String, filePath: String) -> URL? {
        guard id.hasPrefix("voice-"), UUID(uuidString: String(id.dropFirst(6))) != nil else { return nil }
        let supplied = URL(fileURLWithPath: filePath)
        let canonical = supplied.standardizedFileURL.resolvingSymlinksInPath()
        let temp = FileManager.default.temporaryDirectory.standardizedFileURL.resolvingSymlinksInPath()
        guard supplied.lastPathComponent == id + ".m4a", canonical.lastPathComponent == supplied.lastPathComponent,
              canonical.deletingLastPathComponent().path == temp.path else { return nil }
        return canonical
    }

    public struct RecordingJournalRow: Equatable, Sendable {
        public let id: String
        public let conversationId: String
        public let filePath: String
        public let startedAt: Double
        public let stoppedAt: Double?
        public let cancelledAt: Double?
        let reviewed: RecordedRoomRoute?
    }

    public func recordingJournalStart(id: String, conversationId: String, filePath: String,
                                      reviewedGateway: URL? = nil, topicId: String? = nil, replyToId: String? = nil) throws {
        let encoded: String?
        if let gateway = reviewedGateway {
            guard let composerOwner, Self.reviewedRecordingFile(id: id, filePath: filePath) != nil,
                  !conversationId.isEmpty, replyToId?.hasPrefix("local_") != true else { throw CocoaError(.coderInvalidValue) }
            let proof = RecordedRoomRoute(namespace: Self.accountFilename(gateway: gateway.absoluteString, viewerId: composerOwner),
                room: conversationId, process: Self.roomRecordingProcess, topic: topicId, reply: replyToId)
            encoded = String(decoding: try JSONEncoder().encode(proof), as: UTF8.self)
        } else { encoded = nil }
        try dbQueue.write { db in
            if encoded != nil, try Self.dmRetired(db, conversationId) { throw CocoaError(.userCancelled) }
            try db.execute(sql: "INSERT INTO recordingJournal (id, conversationId, filePath, startedAt, stoppedAt, cancelledAt) VALUES (?,?,?,?,NULL,NULL)",
                arguments: [id, conversationId, filePath, Date().timeIntervalSince1970])
            if let encoded {
                try db.execute(sql: "INSERT INTO wave7Cache (key,json,updatedAt) VALUES (?,?,?)",
                    arguments: [Self.roomRecordingKey(id), encoded, Int64(Date().timeIntervalSince1970 * 1000)])
            }
        }
    }

    public func recordingJournalStopped(id: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "UPDATE recordingJournal SET stoppedAt = ? WHERE id = ? AND cancelledAt IS NULL",
                arguments: [Date().timeIntervalSince1970, id])
        }
    }

    /// The user's discard receipt survives process interruption.
    public func recordingJournalCancelled(id: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "UPDATE recordingJournal SET cancelledAt = ? WHERE id = ?", arguments: [Date().timeIntervalSince1970, id])
        }
    }

    private static func retireRoomRecording(_ db: Database, id: String) throws {
        try db.execute(sql: "DELETE FROM recordingJournal WHERE id = ?", arguments: [id])
        try db.execute(sql: "DELETE FROM wave7Cache WHERE key = ?", arguments: [Self.roomRecordingKey(id)])
    }

    public func recordingJournalConsumed(id: String) throws {
        try dbQueue.write { db in try Self.retireRoomRecording(db, id: id) }
    }

    private static let recordingJournalSelect = """
        SELECT j.id,j.conversationId,j.filePath,j.startedAt,j.stoppedAt,j.cancelledAt,w.json AS route
        FROM recordingJournal j LEFT JOIN wave7Cache w ON w.key='room-recording-route:v1|' || j.id
        """

    private static func decodeRecordingJournal(_ row: Row) -> RecordingJournalRow? {
        guard let id: String = row["id"], let room: String = row["conversationId"],
              let file: String = row["filePath"], let started: Double = row["startedAt"] else { return nil }
        let json: String? = row["route"]
        let proof = json.flatMap { try? JSONDecoder().decode(RecordedRoomRoute.self, from: Data($0.utf8)) }
        return RecordingJournalRow(id: id, conversationId: room, filePath: file, startedAt: started,
            stoppedAt: row["stoppedAt"], cancelledAt: row["cancelledAt"], reviewed: proof)
    }

    public func recordingJournalRows() throws -> [RecordingJournalRow] {
        try dbQueue.read { db in
            try Row.fetchAll(db, sql: Self.recordingJournalSelect + " ORDER BY j.startedAt ASC").compactMap(Self.decodeRecordingJournal)
        }
    }

    static func belongsToRecordingProcess(_ proof: RecordedRoomRoute) -> Bool {
        proof.process == Self.roomRecordingProcess
    }

    /// True means the caller can remove its exact temporary file. A different
    /// existing room selection or a stale journal leaves the original intact.
    func recoverReviewedRecording(_ row: RecordingJournalRow, gateway: URL, media: PreparedRoomMedia?, retireMissing: Bool = false) throws -> Bool {
        guard let owner = composerOwner, let proof = row.reviewed,
              proof.namespace == Self.accountFilename(gateway: gateway.absoluteString, viewerId: owner),
              proof.room == row.conversationId, proof.process != Self.roomRecordingProcess || row.cancelledAt != nil else { return false }
        return try dbQueue.write { db in
            guard let current = try Row.fetchOne(db, sql: Self.recordingJournalSelect + " WHERE j.id=?", arguments: [row.id])
                .flatMap(Self.decodeRecordingJournal), current == row else { return false }
            let retired = try Self.dmRetired(db, proof.room)
            let alreadyConsumed = try Bool.fetchOne(db, sql: """
                SELECT EXISTS(SELECT 1 FROM attachmentReceipt WHERE selectionId=?
                UNION ALL SELECT 1 FROM outbox WHERE clientId=?
                UNION ALL SELECT 1 FROM stagedAttachment WHERE conversationId=? AND selectionId=?)
                """, arguments: [row.id, row.id, proof.room, row.id]) ?? false
            if retired || alreadyConsumed || row.cancelledAt != nil || retireMissing {
                try Self.retireRoomRecording(db, id: row.id)
                return true
            }
            guard let media, media.kind == "audio", (1...3_374_900).contains(media.byteCount), let duration = media.durationMs,
                  duration.isFinite, (600...600_000).contains(duration) else { return false }
            try db.execute(sql: """
                INSERT INTO stagedAttachment (\(Self.stagedColumns),createdAt) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(conversationId) DO NOTHING
                """, arguments: [row.id, proof.room, "audio", media.dataUrl, "", false, "Voice note.m4a", media.byteCount,
                                 duration, proof.reply, nil, proof.topic, false, 0, Date().timeIntervalSince1970])
            guard db.changesCount == 1 else { return false }
            try Self.retireRoomRecording(db, id: row.id)
            return true
        }
    }

    public func bumpOutboxAttempts(id: Int64) throws {
        _ = try dbQueue.write { db in
            try db.execute(sql: "UPDATE outbox SET attempts = attempts + 1 WHERE id = :id", arguments: ["id": id])
        }
    }

    public func countOutbox() throws -> Int {
        try dbQueue.read { db in
            try Int.fetchOne(db, sql: "SELECT COUNT(*) FROM outbox") ?? 0
        }
    }

    // drafts (Wave 0 - composer persistence, web pulse-drafts parity)

    /// Empty text is a local tombstone, overriding stale server drafts.
    public func saveDraft(conversationId: String, text: String) throws {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else {
            try deleteDraft(conversationId: conversationId)
            return
        }
        try saveDraftSnapshot(conversationId: conversationId, text: text)
    }

    /// All draft writes and composer sends for this database share an ordering fence.
    private var draftFence: PulseDraftWriteFence { PulseDraftWriteFence.shared(for: storageIdentity) }

    func reserveDraftWrite(conversationId: String) -> UInt64 { draftFence.reserve(conversationId) }
    func captureDraftConsumption(conversationId: String, parentId: String? = nil) -> PulseDraftConsumption {
        PulseDraftConsumption(storageIdentity: storageIdentity, conversationId: conversationId,
            revision: draftFence.current(PulseThreadDraft.key(conversationId, parentId: parentId)), parentId: parentId)
    }

    func saveDraftSnapshot(conversationId: String, text: String, expectedRevision: UInt64? = nil) throws {
        try draftFence.write(conversationId, expected: expectedRevision) {
            let scope=try PulseThreadDraft.scope(conversationId)
            guard try !isDmRetired(scope.room) else{throw CocoaError(.userCancelled)}
            // Try both persistent write paths: a checkpoint error must not prevent a
            // healthy SQLite commit, and a SQLite error keeps the checkpoint.
            let checkpoint = try? draftCheckpoints.write(conversationId, text: text)
            try dbQueue.write { db in try self.writeDraftSnapshot(db, room: conversationId, text: text) }
            if let checkpoint { try? draftCheckpoints.remove(conversationId, id: checkpoint.id) }
        }
    }

    private func writeDraftSnapshot(_ db: Database, room: String, text: String) throws {
        let scope=try PulseThreadDraft.scope(room)
        guard try !Self.dmRetired(db,scope.room) else{throw CocoaError(.userCancelled)}
        try acknowledgeDraftCheckpoint(db, scope: room)
        if let owner = composerOwner {
            let scope = try PulseThreadDraft.scope(room)
            let before = try String.fetchOne(db, sql: "SELECT text FROM draft WHERE conversationId=?", arguments: [room]) ?? ""
            try Self.stageComposer(db, owner: owner, kind: "draft", target: scope.room, room: scope.room, root: scope.root,
                text: text, baseText: before, editedAt: nil)
        }
        try db.execute(sql: """
            INSERT INTO draft (conversationId, text, updatedAt) VALUES (:cid, :text, :updatedAt)
            ON CONFLICT(conversationId) DO UPDATE SET text=:text, updatedAt=:updatedAt
            """, arguments: ["cid": room, "text": text, "updatedAt": PulseOutboxClock.now()])
    }

    /// Local draft for a conversation; nil when absent/blank (legacy consumers).
    public func draft(conversationId: String) -> String? {
        guard let text = draftSnapshot(conversationId: conversationId), !text.isEmpty else { return nil }
        return text
    }

    /// nil means never edited locally; an empty string means explicitly cleared.
    private func recoverableDraftCheckpoint(_ db: Database, room: String) throws -> PulseDraftCheckpointJournal.Snapshot? {
        guard let snapshot = try draftCheckpoints.read(room) else { return nil }
        if let scope=try? PulseThreadDraft.scope(room),try Self.dmRetired(db,scope.room){
            try? draftCheckpoints.remove(room,id:snapshot.id)
            return nil
        }
        let accepted = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [draftCheckpoints.receiptKey(room)])
        if accepted == snapshot.id.uuidString {
            try? draftCheckpoints.remove(room, id: snapshot.id)
            return nil
        }
        return snapshot
    }
    func draftSnapshot(conversationId: String) -> String? {
        try? dbQueue.read { db in
            let scope=try PulseThreadDraft.scope(conversationId)
            guard try !Self.dmRetired(db,scope.room) else{return nil}
            if let snapshot = try recoverableDraftCheckpoint(db, room: conversationId) { return snapshot.text }
            return try String.fetchOne(db, sql: "SELECT text FROM draft WHERE conversationId = :cid",
                arguments: ["cid": conversationId])
        }
    }

    /// Every local draft (chats-list preview rehydration).
    public func allDrafts(includingClears: Bool = false) -> [String: String] {
        let rows = (try? dbQueue.read { try allDraftRowsIncludingCheckpoints($0) }) ?? []
        return Dictionary(rows.filter { includingClears || !$0.text.isEmpty }.map { ($0.conversationId,$0.text) }, uniquingKeysWith: { _, later in later })
    }

    private func allDraftRowsIncludingCheckpoints(_ db: Database) throws -> [DraftRow] {
        let saved = try DraftRow.fetchAll(db, sql: "SELECT * FROM draft ORDER BY updatedAt ASC")
        var rows = Dictionary(saved.map { ($0.conversationId,$0) }, uniquingKeysWith: { _, later in later })
        for scope in try draftCheckpoints.scopes() where !scope.hasPrefix("composer-local-edit:v1|") && !scope.hasPrefix("composer-detached:v1|") {
            if let snapshot = try recoverableDraftCheckpoint(db,room: scope) {
                rows[scope] = DraftRow(conversationId: scope,text: snapshot.text,updatedAt: "checkpoint:" + snapshot.id.uuidString)
            }
        }
        return rows.values.sorted { $0.updatedAt == $1.updatedAt ? $0.conversationId < $1.conversationId : $0.updatedAt < $1.updatedAt }
    }
    public func allDraftRows() throws -> [DraftRow] {
        try dbQueue.read { db in try allDraftRowsIncludingCheckpoints(db).filter { !$0.text.isEmpty } }
    }

    /// Clear only the exact draft the manager displayed, not a newer composer write.
    func deleteDraftIfUnchanged(_ row: DraftRow, revision: UInt64) throws -> Bool {
        try draftFence.removeIfCurrent(row.conversationId, expected: revision) {
            try dbQueue.write { db in
                if let snapshot = try recoverableDraftCheckpoint(db,room: row.conversationId) {
                    guard row.updatedAt == "checkpoint:" + snapshot.id.uuidString, row.text == snapshot.text else { return false }
                } else {
                    let current = try DraftRow.fetchOne(db, sql: "SELECT * FROM draft WHERE conversationId = ?", arguments: [row.conversationId])
                    guard current == row else { return false }
                }
                try self.writeDraftSnapshot(db, room: row.conversationId, text: "")
                return true
            }
        }
    }

    public func deleteDraft(conversationId: String) throws {
        try saveDraftSnapshot(conversationId: conversationId, text: "")
    }

    // call log (W3-b - Wave 3 native calls)

    /// GET /api/calls page → cache, one atomic transaction: full overwrite
    /// per row (the server row is authoritative) + prune beyond the server's
    /// own HISTORY_CAP of 50 so the cache can never outgrow the wire.
    public func upsert(callLog rows: [CallLogEntry]) throws {
        try dbQueue.write { db in
            for row in rows {
                // save = INSERT … ON CONFLICT DO UPDATE: a repeated GET must
                // refresh rows in place, never abort the transaction.
                try row.save(db)
            }
            let keep = Array(
                try String.fetchAll(
                    db,
                    sql: "SELECT id FROM callLogCache ORDER BY startedAt DESC LIMIT 50"
                )
            )
            let keepSet = Set(keep)
            let stale = try String.fetchAll(db, sql: "SELECT id FROM callLogCache")
            for id in stale where !keepSet.contains(id) {
                try db.execute(sql: "DELETE FROM callLogCache WHERE id = :id", arguments: ["id": id])
            }
        }
    }

    /// GET /api/calls reconcile - maps the wire rows (peer identity already
    /// resolved per-viewer server-side) into the cache and prunes everything
    /// the server no longer lists.
    public func syncCallLog(from items: [WireCallLogItem]) throws {
        let rows = items.map { item in
            CallLogEntry(
                id: item.id,
                conversationId: item.conversationId,
                callerId: item.callerId,
                calleeId: item.calleeId,
                kind: item.kind ?? "voice",
                status: item.status,
                durationSec: item.durationSec ?? 0,
                startedAt: item.startedAt,
                outgoing: item.outgoing,
                peerId: item.peer?.id ?? "",
                peerName: item.peer?.name ?? "Unknown",
                peerUsername: item.peer?.username,
                peerColor: item.peer?.color,
                peerAvatar: item.peer?.avatar,
            )
        }
        try dbQueue.write { db in
            for row in rows { try row.save(db) }
            let keep = Set(rows.map(\.id))
            let stale = try String.fetchAll(db, sql: "SELECT id FROM callLogCache")
            for id in stale where !keep.contains(id) {
                try db.execute(sql: "DELETE FROM callLogCache WHERE id = :id", arguments: ["id": id])
            }
        }
    }

    /// Cached history, newest first (mirrors the server's startedAt DESC).
    public func callLog() throws -> [CallLogEntry] {
        try dbQueue.read { db in
            try CallLogEntry.fetchAll(
                db,
                sql: "SELECT * FROM callLogCache ORDER BY startedAt DESC"
            )
        }
    }

    public func clearCallLog() throws {
        // Wipes the visible history cache only - queued single-writer rows
        // stay queued (they still owe the server a POST).
        _ = try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM callLogCache")
        }
    }

    /// Enqueues one terminal POST /api/calls body for the offline flush
    /// (payload dedupe via the UNIQUE payloadJson column - double-enqueue is
    /// a no-op, mirroring the outbox clientId rule).
    public func appendCallLogQueue(payload: [String: Any]) throws {
        let data = try JSONSerialization.data(withJSONObject: payload)
        let json = String(data: data, encoding: .utf8) ?? ""
        guard !json.isEmpty else { return }
        let row = CallLogQueueRow(
            id: nil,
            payloadJson: json,
            attempts: 0,
            createdAt: PulseOutboxClock.now()
        )
        try dbQueue.write { db in
            try db.execute(
                sql: """
                INSERT INTO callLogQueue (payloadJson, attempts, createdAt)
                VALUES (:payload, 0, :createdAt)
                ON CONFLICT(payloadJson) DO NOTHING
                """,
                arguments: ["payload": json, "createdAt": row.createdAt]
            )
        }
    }

    /// Queue snapshot - FIFO drain order (oldest first).
    public func callLogQueueAll() throws -> [CallLogQueueRow] {
        try dbQueue.read { db in
            try CallLogQueueRow.fetchAll(db, sql: "SELECT * FROM callLogQueue ORDER BY id ASC")
        }
    }

    public func deleteCallLogQueue(id: Int64) throws {
        _ = try dbQueue.write { db in
            try db.execute(sql: "DELETE FROM callLogQueue WHERE id = :id", arguments: ["id": id])
        }
    }

    public func bumpCallLogQueueAttempts(id: Int64) throws {
        _ = try dbQueue.write { db in
            try db.execute(
                sql: "UPDATE callLogQueue SET attempts = attempts + 1 WHERE id = :id",
                arguments: ["id": id]
            )
        }
    }
}

/// GRDB row record for the conversation cache.
struct PulseConversationRow: Codable, FetchableRecord, PersistableRecord, TableRecord {
    static let databaseTableName = "conversation"

    var id: String
    var kind: String
    var title: String
    var lastMessagePreview: String?
    var lastActivityAt: String?
    var unreadCount: Int
    var isPinned: Bool
    var isMuted: Bool
    var isArchived: Bool
    var wireJson: String?

    func toDomain() -> PulseConversation {
        if let wireJson, let data = wireJson.data(using: .utf8),
           let summary = try? JSONDecoder().decode(WireConversationSummary.self, from: data) {
            return summary.removingExpiredSummary().toDomain()
        }
        return PulseConversation(
            id: id,
            kind: PulseConversation.Kind(rawValue: kind) ?? .DM,
            title: title,
            avatar: nil,
            lastMessagePreview: lastMessagePreview,
            lastActivityAt: lastActivityAt,
            unreadCount: unreadCount,
            isPinned: isPinned,
            isMuted: isMuted,
            isArchived: isArchived,
            wireJson: wireJson,
        )
    }
}

struct RoomQueueCounts: Equatable, Sendable {
    let waiting: Int
    let rejected: Int
    var total: Int { waiting + rejected }
    var label: String { [rejected > 0 ? "\(rejected) not sent" : nil,
                         waiting > 0 ? "\(waiting) waiting" : nil].compactMap { $0 }.joined(separator: " · ") }
}

struct RoomQueueStamp: Decodable, FetchableRecord, Identifiable, Equatable, Sendable {
    let id: Int64
    let clientId: String
    let kind: String
    let createdAt: String
    let rejected: Bool
    let plainReview: Bool
    // Recognize only the byte-exact small envelopes emitted by PulseTextDelivery.
    // Any unfamiliar or richer context stays in the existing full manager.
    static let simpleKind = #"{"kind":"text"}"#
    static let simpleNamed = #"{"kind":"text","anon":false}"#
    static let namedSimple = #"{"anon":false,"kind":"text"}"#
    static func plainEnvelope(_ raw: String?) -> Bool {
        raw == nil || raw == simpleKind || raw == simpleNamed || raw == namedSimple
    }
    var title: String {
        switch kind { case "image": "Photo"; case "audio", "voice": "Voice message"; case "file": "Document"; case "sticker": "Sticker"; default: "Message" }
    }
}

/// One held-for-later outgoing message (web QueuedMessage parity).
public struct OutboxRow: Codable, FetchableRecord, PersistableRecord, Equatable, Sendable {
    public static let databaseTableName = "outbox"

    public var id: Int64?
    public var conversationId: String
    public var clientId: String
    public var content: String
    public var kind: String
    public var createdAt: String
    public var attempts: Int
    /// R1-W2B D28 - the queued forward envelope (JSON string of
    /// PulseOutboxForward); nil for plain text sends. Optional decodes as
    /// nil on rows written before the v8 column existed.
    public var payloadJson: String?
    public var failureReason: String?

    public init(id: Int64?, conversationId: String, clientId: String, content: String,
                kind: String, createdAt: String, attempts: Int, payloadJson: String? = nil, failureReason: String? = nil) {
        self.id = id
        self.conversationId = conversationId
        self.clientId = clientId
        self.content = content
        self.kind = kind
        self.createdAt = createdAt
        self.attempts = attempts
        self.payloadJson = payloadJson
        self.failureReason = failureReason
    }
}

/// One per-conversation composer draft (web draft store parity).
public struct DraftRow: Codable, FetchableRecord, PersistableRecord, Equatable, Sendable {
    public static let databaseTableName = "draft"

    public var conversationId: String
    public var text: String
    public var updatedAt: String

    public init(conversationId: String, text: String, updatedAt: String) {
        self.conversationId = conversationId
        self.text = text
        self.updatedAt = updatedAt
    }
}

/// One call-history row (W3-b - mirror of the server CallLogItem with the
/// peer denormalized so the offline list renders exactly the online one).
public struct CallLogEntry: Codable, FetchableRecord, PersistableRecord, Equatable, Sendable, Identifiable {
    public static let databaseTableName = "callLogCache"

    public var id: String
    public var conversationId: String
    public var callerId: String
    public var calleeId: String
    /// "voice" | "video" (wire CallKind).
    public var kind: String
    /// "completed" | "missed" | "declined" (wire CallStatus).
    public var status: String
    public var durationSec: Int
    /// ISO-8601 (wire startedAt).
    public var startedAt: String
    /// true when the listing viewer was the caller of this row.
    public var outgoing: Bool
    // Denormalized peer (the OTHER party relative to the viewer).
    public var peerId: String
    public var peerName: String
    public var peerUsername: String?
    public var peerColor: String?
    public var peerAvatar: String?

    public init(
        id: String,
        conversationId: String,
        callerId: String,
        calleeId: String,
        kind: String,
        status: String,
        durationSec: Int,
        startedAt: String,
        outgoing: Bool,
        peerId: String,
        peerName: String,
        peerUsername: String? = nil,
        peerColor: String? = nil,
        peerAvatar: String? = nil
    ) {
        self.id = id
        self.conversationId = conversationId
        self.callerId = callerId
        self.calleeId = calleeId
        self.kind = kind
        self.status = status
        self.durationSec = durationSec
        self.startedAt = startedAt
        self.outgoing = outgoing
        self.peerId = peerId
        self.peerName = peerName
        self.peerUsername = peerUsername
        self.peerColor = peerColor
        self.peerAvatar = peerAvatar
    }

    /// The peer as a domain CallPeer (avatar/name UI rendering).
    public var peer: CallPeer {
        CallPeer(id: peerId, name: peerName, color: peerColor, avatar: peerAvatar)
    }
}

/// One queued POST /api/calls body (offline flush - PulseOutboxEngine parity).
public struct CallLogQueueRow: Codable, FetchableRecord, PersistableRecord, Equatable, Sendable {
    public static let databaseTableName = "callLogQueue"

    public var id: Int64?
    /// The serialized POST body ({ userId, conversationId, peerId, kind,
    /// status, durationSec }) - UNIQUE, so a retry storm can't double-write.
    public var payloadJson: String
    public var attempts: Int
    public var createdAt: String

    public init(id: Int64?, payloadJson: String, attempts: Int, createdAt: String) {
        self.id = id
        self.payloadJson = payloadJson
        self.attempts = attempts
        self.createdAt = createdAt
    }

    /// Decoded POST body; corrupt rows are skipped by the flusher.
    public func payload() -> [String: Any]? {
        guard let data = payloadJson.data(using: .utf8),
              let payload = try? JSONSerialization.jsonObject(with: data),
              JSONSerialization.isValidJSONObject(payload) else { return nil }
        return payload as? [String: Any]
    }
}

/// Shared timestamp helper for outbox/draft rows (ISO-8601, wire-compatible).
enum PulseOutboxClock {
    private static let formatter: ISO8601DateFormatter = {
        let f = ISO8601DateFormatter()
        f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
        return f
    }()

    static func now() -> String {
        formatter.string(from: Date())
    }
}

/// The visibility clock re-queries only when a relevant cached root/reply expires.
struct ThreadReplyCountSnapshot: Equatable {
    var counts: [String: Int] = [:]
    var nextExpiry: Date?
}

/// In-memory ordering evidence, scoped to this account's store lifetime. The
/// database queue serializes writers; the lock also permits a pre-HTTP capture
/// from another executor. This never supplies Seen proof or survives a restart.
/// A background receiver can open the same account file independently of
/// the mounted views. Share the in-process ordering fence by that file, not
/// across different signed-in accounts or gateway-scoped account files.
private final class InboxSnapshotOrders: @unchecked Sendable {
    private final class Entry {
        weak var order: InboxSnapshotCommitOrder?
        init(_ order: InboxSnapshotCommitOrder) { self.order = order }
    }

    static let shared = InboxSnapshotOrders()
    private let lock = NSLock()
    private var byStorage: [String: Entry] = [:]

    func forStorage(_ identity: String) -> InboxSnapshotCommitOrder {
        lock.lock(); defer { lock.unlock() }
        if let active = byStorage[identity]?.order { return active }
        byStorage = byStorage.filter { $0.value.order != nil }
        let created = InboxSnapshotCommitOrder()
        byStorage[identity] = Entry(created)
        return created
    }
}

private final class InboxSnapshotCommitOrder: @unchecked Sendable {
    private let lock = NSLock()
    private var issued: UInt64 = 0
    private var barrier: UInt64 = 0
    private var accepted: UInt64 = 0

    func begin() -> UInt64 {
        lock.lock(); defer { lock.unlock() }
        issued &+= 1
        return issued
    }

    func invalidate() {
        lock.lock(); defer { lock.unlock() }
        issued &+= 1
        barrier = issued
    }

    func ownsCommit(_ request: UInt64) -> Bool {
        lock.lock(); defer { lock.unlock() }
        return request == accepted && request > barrier
    }

    func commit(_ request: UInt64, write: () throws -> Set<String>) rethrows -> Set<String>? {
        lock.lock(); defer { lock.unlock() }
        guard request > barrier && request > accepted && request <= issued else { return nil }
        let roomIDs = try write()
        accepted = request
        return roomIDs
    }

    func mutate(_ write: () throws -> Void) rethrows {
        lock.lock(); defer { lock.unlock() }
        try write()
        issued &+= 1
        barrier = issued
    }
}

private final class MessageSnapshotVersions: @unchecked Sendable {
    private let lock = NSLock()
    private var versions: [String: UInt64] = [:]
    private var requests: [String: UInt64] = [:]
    private var nextRequest: UInt64 = 0
    func begin() -> UInt64 {
        lock.lock(); defer { lock.unlock() }
        nextRequest &+= 1
        return nextRequest
    }
    func accepts(_ id: String, request: UInt64?) -> Bool {
        lock.lock(); defer { lock.unlock() }
        return request.map { (requests[id] ?? 0) <= $0 } ?? true
    }
    func version(_ id: String) -> UInt64 {
        lock.lock(); defer { lock.unlock() }
        return versions[id] ?? 0
    }
    func note(_ ids: [String], request: UInt64? = nil) {
        lock.lock(); defer { lock.unlock() }
        for id in Set(ids) {
            versions[id, default: 0] &+= 1
            if let request { requests[id] = max(requests[id] ?? 0, request) }
        }
    }
}

// Bookmark journals share the account-owned durable metadata table. They are
// not feature caches: never retire an intent from an unbound HTTP error.
extension PulseStore {
    private static func savedPrefix(_ owner: String, _ id: String? = nil) -> String {
        "saved-intent:v1|\(owner)|" + (id.map { "\($0)|" } ?? "")
    }
    private static func savedVersionKey(_ owner: String, _ id: String) -> String { "saved-version:v1|\(owner)|\(id)" }
    private static func savedPending(_ db: Database, owner: String, id: String) throws -> Bool {
        let prefix = savedPrefix(owner, id)
        return try Bool.fetchOne(db, sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE substr(key,1,length(?)) = ?)", arguments: [prefix, prefix]) ?? false
    }
    private static func savedMetadata(_ db: Database, key: String, json: String, order: Int64 = 0) throws {
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES (?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt", arguments: [key,json,order])
    }
    func beginSavedSnapshot() -> UInt64 { savedSnapshotVersions.begin() }

    func enqueueSavedIntent(owner: String, message: WireChatMessage, saved: Bool) throws {
        let request = beginSavedSnapshot()
        try dbQueue.write { db in
            guard try !Self.dmRetired(db, message.conversationId) else { throw CocoaError(.userCancelled) }
            if saved {
                guard let row = try Row.fetchOne(db, sql:"SELECT * FROM message WHERE id=?", arguments:[message.id]),
                      let current = Self.messageRow(from: row), current.conversationId == message.conversationId,
                      current.canUseSavedLibrary else {
                    throw PulseAPIClient.Failure(kind:.forbidden,message:"Protected messages stay in their original chat.")
                }
                if let id = current.parentId {
                    guard !(try Self.threadIsDenied(db, rootId:id)),
                          let row = try Row.fetchOne(db, sql:"SELECT * FROM message WHERE id=?", arguments:[id]),
                          let root = Self.messageRow(from: row), root.expiresAt == nil,
                          PulseRemediationLogic.threadRootAvailable(root, roomId:current.conversationId, rootId:id) else {
                        throw PulseAPIClient.Failure(kind:.forbidden,message:"This reply cannot be added to Saved.")
                    }
                }
            }
            let prefix = Self.savedPrefix(owner, message.id)
            let head = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: ["saved-head:v1|\(owner)|\(message.id)"])
            let previous = try head.flatMap { id in try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [prefix + id]) }
                .map { try JSONDecoder().decode(PulseSavedIntent.self, from: Data($0.utf8)) }
            let version = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [Self.savedVersionKey(owner,message.id)]) ?? "0"
            let intent = PulseSavedIntent(owner: owner, messageId: message.id, conversationId: message.conversationId, saved: saved,
                clientId: UUID().uuidString, expectedRevision: previous == nil ? version : nil, predecessorClientId: previous?.clientId)
            let all = Self.savedPrefix(owner)
            let order = try Int64.fetchOne(db, sql: "SELECT COALESCE(MAX(updatedAt),0)+1 FROM wave7Cache WHERE substr(key,1,length(?))=?", arguments: [all,all]) ?? 1
            try Self.savedMetadata(db, key: intent.key, json: String(decoding: JSONEncoder().encode(intent), as: UTF8.self), order: order)
            try Self.savedMetadata(db, key: "saved-head:v1|\(owner)|\(message.id)", json: intent.clientId)
            try Self.savedMetadata(db, key: Self.savedVersionKey(owner,message.id), json: version)
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: ["saved-sync-notice:v1|\(owner)"])
            if saved {
                try db.execute(sql: "INSERT INTO savedMessages(messageId,conversationId,savedAt) VALUES (?,?,?) ON CONFLICT(messageId) DO UPDATE SET savedAt=excluded.savedAt",
                    arguments: [message.id,message.conversationId,Self.savedStamp()])
            } else { try db.execute(sql: "DELETE FROM savedMessages WHERE messageId=?", arguments: [message.id]) }
            savedSnapshotVersions.note([message.id], request: request)
        }
    }
    private static func savedStamp() -> String {
        let formatter = ISO8601DateFormatter(); formatter.formatOptions = [.withInternetDateTime,.withFractionalSeconds]
        return formatter.string(from: Date())
    }
    private static func purgeRetiredSavedIntents(_ db: Database, owner: String, room: String) throws {
        let prefix = savedPrefix(owner)
        var after = ""
        while true {
            let rows = try Row.fetchAll(db, sql: """
                SELECT key,json FROM wave7Cache WHERE key>? AND substr(key,1,length(?))=? ORDER BY key LIMIT 100
                """, arguments: [after,prefix,prefix])
            for row in rows {
                let key: String = row["key"], json: String = row["json"]
                after = key
                guard let intent = try? JSONDecoder().decode(PulseSavedIntent.self,from:Data(json.utf8)),
                      (try? intent.validate(owner:owner,rowKey:key)) != nil,
                      intent.conversationId == room else { continue }
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key IN (?,?)",
                               arguments: [key,"saved-head:v1|\(owner)|\(intent.messageId)"])
            }
            if rows.count < 100 { break }
        }
    }

    func pendingSaved(owner: String) throws -> [PulseSavedIntent] {
        try dbQueue.write { db in
            let prefix = Self.savedPrefix(owner)
            let rows = try Row.fetchAll(db, sql: "SELECT key,json FROM wave7Cache WHERE substr(key,1,length(?))=? ORDER BY updatedAt,key LIMIT 100", arguments: [prefix,prefix])
            var intents: [PulseSavedIntent] = []
            for row in rows {
                let key: String = row["key"], json: String = row["json"]
                do {
                    let intent = try JSONDecoder().decode(PulseSavedIntent.self, from: Data(json.utf8))
                    try intent.validate(owner: owner, rowKey: key)
                    if try Self.dmRetired(db,intent.conversationId) {
                        try db.execute(sql: "DELETE FROM wave7Cache WHERE key IN (?,?)",
                                       arguments: [key,"saved-head:v1|\(owner)|\(intent.messageId)"])
                        continue
                    }
                    intents.append(intent)
                } catch {
                    // Retain unreadable bytes and pending status, but do not let
                    // one damaged record prevent unrelated messages from syncing.
                    try db.execute(sql: "UPDATE wave7Cache SET updatedAt=(SELECT COALESCE(MAX(updatedAt),0)+1 FROM wave7Cache WHERE substr(key,1,length(?))=?) WHERE key=?", arguments: [prefix,prefix,key])
                    try Self.savedMetadata(db, key: "saved-sync-notice:v1|\(owner)", json: "Some saved changes could not be read from storage. They are retained on this device; other changes can still sync.")
                }
            }
            return intents
        }
    }
    func hasPendingSaved(owner: String) throws -> Bool {
        try dbQueue.read { db in
            let prefix = Self.savedPrefix(owner)
            return try Bool.fetchOne(db, sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE substr(key,1,length(?))=?)", arguments: [prefix,prefix]) ?? false
        }
    }
    /// Server revisions order commits, not HTTP starts. Keep the canonical state
    /// even behind an optimistic marker so a late terminal ACK can retire its
    /// intent without restoring an older marker or losing a newer visibility read.
    private func mergeSavedState(_ incoming: WireSavedStateReceipt, db: Database, snapshot: UInt64) throws {
        let key = "saved-canonical:v1|\(incoming.userId)|\(incoming.messageId)"
        let previous = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: [key])
            .map { try JSONDecoder().decode(WireSavedStateReceipt.self, from: Data($0.utf8)) }
        if let previous { try previous.validate(owner: incoming.userId, id: incoming.messageId) }
        let comparison = previous.map { WireSavedStateReceipt.compareRevisions(incoming.revision!, $0.revision!) } ?? 1
        let accepts = comparison > 0 || (comparison == 0 && savedSnapshotVersions.accepts(incoming.messageId, request: snapshot))
        let state = accepts ? incoming : previous!
        if accepts {
            try Self.savedMetadata(db, key: key, json: String(decoding: JSONEncoder().encode(state), as: UTF8.self))
            try Self.savedMetadata(db, key: Self.savedVersionKey(state.userId,state.messageId), json: state.revision!)
            savedSnapshotVersions.note([state.messageId], request: snapshot)
        }
        if try !Self.savedPending(db, owner: state.userId, id: state.messageId) {
            if state.saved && state.visible == true {
                try db.execute(sql: "INSERT INTO savedMessages(messageId,conversationId,savedAt) SELECT id,conversationId,? FROM message WHERE id=? ON CONFLICT(messageId) DO UPDATE SET savedAt=excluded.savedAt", arguments: [state.savedAt,state.messageId])
            } else { try db.execute(sql: "DELETE FROM savedMessages WHERE messageId=?", arguments: [state.messageId]) }
        }
    }
    func acceptSavedState(_ state: WireSavedStateReceipt, intent: PulseSavedIntent? = nil, snapshot: UInt64) throws {
        try state.validate(owner: intent?.owner ?? state.userId, id: intent?.messageId ?? state.messageId, intent: intent)
        try dbQueue.write { db in
            if let intent { try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: [intent.key]) }
            try mergeSavedState(state, db: db, snapshot: snapshot)
            if let intent {
                if ["conflict", "rejected"].contains(state.outcome ?? "") {
                    let text = state.outcome == "conflict" ? "Saved state changed on another device. Review it before trying again." : "A saved change was refused because the message or access changed."
                    try Self.savedMetadata(db, key: "saved-sync-notice:v1|\(state.userId)", json: text)
                } else if try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: ["saved-head:v1|\(state.userId)|\(state.messageId)"]) == intent.clientId {
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: ["saved-sync-notice:v1|\(state.userId)"])
                }
            }
        }
    }
    func deferSavedIntent(_ intent: PulseSavedIntent) throws {
        try dbQueue.write { db in
            let prefix = Self.savedPrefix(intent.owner)
            try db.execute(sql: "UPDATE wave7Cache SET updatedAt=(SELECT COALESCE(MAX(updatedAt),0)+1 FROM wave7Cache WHERE substr(key,1,length(?))=?) WHERE key=?", arguments: [prefix,prefix,intent.key])
        }
    }
    func seedSavedVersions(owner: String) throws {
        try dbQueue.write { db in
            try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache(key,json,updatedAt) SELECT ? || messageId,'0',0 FROM savedMessages", arguments: ["saved-version:v1|\(owner)|"])
        }
    }
    func savedVersionPage(owner: String, after: String) throws -> [String] {
        try dbQueue.read { db in
            let prefix = "saved-version:v1|\(owner)|"
            return try String.fetchAll(db, sql: "SELECT key FROM wave7Cache WHERE substr(key,1,length(?))=? AND key>? ORDER BY key LIMIT 100", arguments: [prefix,prefix,after])
        }
    }
    private static func savedStatus(_ db: Database, owner: String) throws -> String? {
        let prefix = savedPrefix(owner)
        let pending = try Bool.fetchOne(db, sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE substr(key,1,length(?))=?)", arguments: [prefix,prefix]) ?? false
        let notice = try String.fetchOne(db, sql: "SELECT json FROM wave7Cache WHERE key=?", arguments: ["saved-sync-notice:v1|\(owner)"])
        let text = [pending ? "Saved changes are waiting to sync." : nil, notice].compactMap { $0 }.joined(separator: " ")
        return text.isEmpty ? nil : text
    }
    func observeSavedSyncStatus(owner: String) -> DatabasePublishers.Value<String?> {
        ValueObservation.tracking { db in try Self.savedStatus(db, owner: owner) }.publisher(in: dbQueue)
    }
    func cachedSavedOfflinePage(owner: String, cursor: String?) throws -> PulseSavedCachedPage {
        var edge: PulseSavedOfflineCursor?
        if let cursor {
            guard cursor.hasPrefix("local-saved:"), let data = Data(base64Encoded: String(cursor.dropFirst(12))) else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Invalid cached saved page.")
            }
            edge = try JSONDecoder().decode(PulseSavedOfflineCursor.self, from: data)
            guard edge?.owner == owner else { throw CancellationError() }
        }
        return try dbQueue.read { db in
            let rows = try Row.fetchAll(db, sql: "SELECT messageId,savedAt FROM savedMessages WHERE ? IS NULL OR savedAt<? OR (savedAt=? AND messageId<?) ORDER BY savedAt DESC,messageId DESC LIMIT 101", arguments: [edge?.at,edge?.at,edge?.at,edge?.id])
            let page = Array(rows.prefix(100))
            var next: String?
            if rows.count > 100, let last = page.last {
                next = "local-saved:" + (try JSONEncoder().encode(PulseSavedOfflineCursor(owner: owner, at: last["savedAt"], id: last["messageId"]))).base64EncodedString()
            }
            return PulseSavedCachedPage(items: try Self.savedItems(in: db, now: Date(), selectedIds: page.map { $0["messageId"] }, limit: 100), nextCursor: next)
        }
    }
}

// Composer operations intentionally live outside ordinary cache eviction. Draft
// consumption and its server-clear command share the outgoing SQLite transaction.
extension PulseStore {
    struct ComposerRow { let intent: PulseComposerIntent }
    private static func composerPrefix(_ owner: String) -> String { "composer-intent:v1|\(owner)|" }
    private static func composerHead(_ key: String) -> String { key.replacingOccurrences(of: "composer-intent:v1|", with: "composer-head:v1|") }
    private static func heldComposer(_ key: String) -> String { key.replacingOccurrences(of: "composer-intent:v1|", with: "composer-blocked:v1|") }
    private static func composerKey(owner: String, kind: String, target: String, root: String?) -> String {
        let scope = [kind,target,root ?? ""].map { "\($0.utf16.count):\($0)" }.joined()
        return composerPrefix(owner) + SHA256.hash(data: Data(scope.utf8)).map { String(format: "%02x",$0) }.joined()
    }
    private static func composerKey(_ intent: PulseComposerIntent) -> String {
        composerKey(owner: intent.owner,kind: intent.kind,target: intent.targetId,root: intent.rootId)
    }
    private static func decodeComposer(_ json: String, key: String) throws -> PulseComposerIntent {
        let value = try JSONDecoder().decode(PulseComposerIntent.self,from: Data(json.utf8))
        let expected = composerKey(value)
        guard ["edit","draft"].contains(value.kind), !value.owner.isEmpty, !value.targetId.isEmpty,
              !value.conversationId.isEmpty, UUID(uuidString: value.desiredId) != nil,
              key == expected || key == heldComposer(expected) else { throw CocoaError(.coderInvalidValue) }
        return value
    }
    private static func composer(_ db: Database, key: String) throws -> PulseComposerIntent? {
        guard let json = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [key]) else { return nil }
        return try decodeComposer(json,key: key)
    }
    private static func putComposer(_ db: Database, key: String, value: PulseComposerIntent) throws {
        guard try !Self.dmRetired(db,value.conversationId) else{throw CocoaError(.userCancelled)}
        let prefix = composerPrefix(value.owner)
        let order = try Double.fetchOne(db,sql: "SELECT COALESCE(MAX(updatedAt),0)+1 FROM wave7Cache WHERE substr(key,1,length(?))=?",arguments: [prefix,prefix]) ?? 1
        let json = String(decoding: try JSONEncoder().encode(value),as: UTF8.self)
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt",arguments: [key,json,order])
    }
    private static func stageComposer(_ db: Database, owner: String, kind: String, target: String, room: String, root: String?, text: String, baseText: String, editedAt: String?, localEditRevision: String? = nil) throws {
        let key = composerKey(owner: owner,kind: kind,target: target,root: root)
        let previous = try composer(db,key: key) ?? composer(db,key: heldComposer(key))
        if let previous, previous.text.utf16.elementsEqual(text.utf16), previous.blocked == nil { return }
        let baseline = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [composerHead(key)])
            .map { try JSONDecoder().decode(PulseComposerReceipt.self,from: Data($0.utf8)) }
        let value = PulseComposerIntent(owner: owner,kind: kind,targetId: target,conversationId: room,rootId: root,
            desiredId: UUID().uuidString.lowercased(),text: text,baseText: kind == "edit" ? baseText : previous?.baseText ?? baseText,
            baseEditedAt: kind == "edit" ? editedAt : previous != nil ? previous!.baseEditedAt : editedAt,
            baseRevision: kind == "edit" ? (baseline?.matchesBaselineText(baseText) == true && PulseFormat.date(baseline?.editedAt) == PulseFormat.date(editedAt) ? baseline?.revision : nil) : previous != nil ? previous!.baseRevision : baseline?.revision,
            localEditRevision: localEditRevision,flight: previous?.flight,blocked: nil)
        try putComposer(db,key: key,value: value)
        try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [heldComposer(key)])
    }
    func enqueueComposerEdit(_ message: WireChatMessage, text: String, owner: String) throws {
        guard composerOwner == nil || composerOwner == owner, message.senderId == owner else { throw CocoaError(.coderInvalidValue) }
        try draftFence.withEditSnapshot(Self.localEditKey(owner: owner,id: message.id)) { memory in
            let buffered = memory
            try dbQueue.write { db in
                let local = try buffered ?? self.recoveryLocalEdit(db,owner: owner,id: message.id)
                if let local { try Self.putLocalEdit(db,owner: owner,id: message.id,value: local) }
                try self.acknowledgeDraftCheckpoint(db, scope: Self.localEditKey(owner: owner,id: message.id))
                try Self.stageComposer(db,owner: owner,kind: "edit",target: message.id,room: message.conversationId,root: nil,
                    text: text,baseText: local?.baseText ?? message.content,editedAt: local != nil ? local!.baseEditedAt : message.editedAt,localEditRevision: local?.revision)
            }
            memory = nil
        }
    }
    func composerEditPending(owner: String, id: String) throws -> Bool {
        try dbQueue.read { db in
            let key = Self.composerKey(owner: owner,kind: "edit",target: id,root: nil)
            return try Bool.fetchOne(db,sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE key IN (?,?))",arguments: [key,Self.heldComposer(key)]) ?? false
        }
    }
    func pendingComposerCount(owner: String) throws -> Int {
        try dbQueue.read { db in
            let prefix = Self.composerPrefix(owner)
            return try Int.fetchOne(db,sql: "SELECT COUNT(*) FROM wave7Cache WHERE substr(key,1,length(?))=?",arguments: [prefix,prefix]) ?? 0
        }
    }
    func composerPage(owner: String, held: Bool = false) throws -> [ComposerRow] {
        try dbQueue.write { db in
            let prefix = held ? Self.heldComposer(Self.composerPrefix(owner)) : Self.composerPrefix(owner)
            let rows = try Row.fetchAll(db,sql: "SELECT key,json,updatedAt FROM wave7Cache WHERE substr(key,1,length(?))=? ORDER BY updatedAt,key LIMIT 100",arguments: [prefix,prefix])
            var result: [ComposerRow] = []
            for row in rows {
                let key: String = row["key"], json: String = row["json"]
                do { result.append(ComposerRow(intent: try Self.decodeComposer(json,key: key))) }
                catch {
                    // Keep unparseable bytes; isolate them from the transport queue.
                    if !held {
                        let order: Double = row["updatedAt"]
                        try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?)",arguments: [Self.heldComposer(key),json,order])
                        try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [key,json])
                    }
                }
            }
            return result
        }
    }
    func freezeComposer(_ desired: PulseComposerIntent, revision: String) throws -> PulseComposerIntent? {
        try dbQueue.write { db in
            let key = Self.composerKey(desired)
            guard var latest = try Self.composer(db,key: key), latest.desiredId == desired.desiredId, latest.flight == nil else { return nil }
            latest.flight = PulseComposerFlight(clientId: latest.desiredId,text: latest.text,expectedRevision: revision,localEditRevision: latest.localEditRevision)
            try Self.putComposer(db,key: key,value: latest)
            return latest
        }
    }
    func blockComposer(_ requested: PulseComposerIntent, notice: String) throws {
        try dbQueue.write { db in
            let key = Self.composerKey(requested)
            guard var latest = try Self.composer(db,key: key),
                  (requested.flight != nil ? latest.flight?.clientId == requested.flight?.clientId : latest.desiredId == requested.desiredId) else { return }
            latest.blocked = notice
            try Self.putComposer(db,key: Self.heldComposer(key),value: latest)
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [key])
        }
    }
    func deferComposer(_ requested: PulseComposerIntent) throws {
        try dbQueue.write { db in
            let key = Self.composerKey(requested)
            if let latest = try Self.composer(db,key: key) { try Self.putComposer(db,key: key,value: latest) }
        }
    }
    func acceptComposer(_ requested: PulseComposerIntent, receipt: PulseComposerReceipt) throws {
        try receipt.validate(requested,flight: requested.flight)
        try dbQueue.write { db in
            let key = Self.composerKey(requested)
            guard var latest = try Self.composer(db,key: key), let flight = requested.flight,
                  latest.flight?.clientId == flight.clientId else { return }
            if receipt.outcome != "applied" {
                latest.flight = nil; latest.blocked = "A newer server change won. Your text is retained for review."
                try Self.putComposer(db,key: Self.heldComposer(key),value: latest)
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [key])
            } else {
                try Self.recordComposerBaseline(db,receipt: receipt)
                if requested.kind == "edit", let version = flight.localEditRevision,
                   let local = try Self.localEdit(db,owner: requested.owner,id: requested.targetId),
                   local.revision == version, local.text.trimmingCharacters(in: .whitespacesAndNewlines).utf16.elementsEqual(flight.text.utf16) {
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [Self.localEditKey(owner: requested.owner,id: requested.targetId)])
                }
                if requested.kind == "edit", let row = try Row.fetchOne(db,sql: "SELECT * FROM message WHERE id=?",arguments: [requested.targetId]),
                   var current = Self.messageRow(from: row), current.senderId == requested.owner, current.deletedAt == nil,
                   (PulseFormat.date(current.editedAt) ?? .distantPast) <= (PulseFormat.date(receipt.editedAt) ?? .distantPast) {
                    current.content = receipt.text; current.editedAt = receipt.editedAt
                    _ = try Self.writeAcknowledgedMessage(current,db: db)
                    messageSnapshotVersions.note([current.id])
                }
                if latest.desiredId == flight.clientId { try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [key]) }
                else {
                    latest.flight = nil
                    if latest.kind == "draft" { latest.baseText = receipt.text; latest.baseEditedAt = receipt.editedAt; latest.baseRevision = receipt.revision }
                    try Self.putComposer(db,key: key,value: latest)
                }
            }
        }
    }
    private static func recordComposerBaseline(_ db: Database, receipt: PulseComposerReceipt) throws {
        let key = composerHead(composerKey(owner: receipt.userId,kind: receipt.kind,target: receipt.targetId,root: receipt.rootId))
        let json = String(decoding: try JSONEncoder().encode(receipt.metadataBaseline),as: UTF8.self)
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt",arguments: [key,json,Date().timeIntervalSince1970])
    }
    private func recoveryLocalEdit(_ db: Database, owner: String, id: String) throws -> PulseComposerLocalEdit? {
        if let snapshot = try recoverableDraftCheckpoint(db, room: Self.localEditKey(owner: owner,id: id)) {
            return try JSONDecoder().decode(PulseComposerLocalEdit.self,from: Data(snapshot.text.utf8))
        }
        return try Self.localEdit(db,owner: owner,id: id)
    }
    private func acknowledgeRetiredDraftCheckpoint(_ db: Database, scope: String) throws {
        // A corrupt or inaccessible local file must not roll back the room tombstone.
        guard let snapshot = try? draftCheckpoints.read(scope) else { return }
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json",
                       arguments: [draftCheckpoints.receiptKey(scope),snapshot.id.uuidString])
    }

    private func acknowledgeDraftCheckpoint(_ db: Database, scope: String) throws {
        if let snapshot = try draftCheckpoints.read(scope) {
            try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json", arguments: [draftCheckpoints.receiptKey(scope),snapshot.id.uuidString])
        }
    }
    /// New entries carry a room; old entries need a matching owner/message row.
    /// A legacy item with no row does not prove that its chat is still available.
    private static func draftRecoveryRoom(_ db: Database, key: String, json: String, owner: String) throws -> String? {
        let prefix = localEditKey(owner: owner, id: "")
        if key.hasPrefix(prefix) {
            guard let value = try? JSONDecoder().decode(PulseComposerLocalEdit.self, from: Data(json.utf8)) else { return nil }
            let messageId = String(key.dropFirst(prefix.count))
            guard !messageId.isEmpty else { return nil }
            let cached = try String.fetchOne(db, sql: "SELECT conversationId FROM message WHERE id=? AND authorId=?",
                                           arguments: [messageId, owner])
            if let room = value.conversationId {
                guard !room.isEmpty, cached == nil || cached == room else { return nil }
                return room
            }
            return cached
        }
        if key.hasPrefix("composer-detached:v1|\(owner)|") {
            return (try? JSONDecoder().decode(PulseDetachedDraft.self, from: Data(json.utf8)))?.conversationId
        }
        return nil
    }

    private static func localEditKey(owner: String, id: String) -> String { "composer-local-edit:v1|\(owner)|\(id)" }
    private static func localEdit(_ db: Database, owner: String, id: String) throws -> PulseComposerLocalEdit? {
        guard let json = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [localEditKey(owner: owner,id: id)]) else { return nil }
        return try JSONDecoder().decode(PulseComposerLocalEdit.self,from: Data(json.utf8))
    }
    private static func putLocalEdit(_ db: Database, owner: String, id: String, value: PulseComposerLocalEdit) throws {
        let json = String(decoding: try JSONEncoder().encode(value),as: UTF8.self)
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt",arguments: [localEditKey(owner: owner,id: id),json,Date().timeIntervalSince1970])
    }
    func saveComposerEdit(_ message: WireChatMessage, text: String, owner: String) throws {
        guard try !isDmRetired(message.conversationId) else{throw CocoaError(.userCancelled)}
        guard composerOwner == nil || composerOwner == owner, message.senderId == owner else { throw CocoaError(.coderInvalidValue) }
        try draftFence.withEditSnapshot(Self.localEditKey(owner: owner,id: message.id)) { memory in
            let previous = try memory ?? dbQueue.read { try self.recoveryLocalEdit($0,owner: owner,id: message.id) }
            let value = PulseComposerLocalEdit(text: text,baseText: previous?.baseText ?? message.content,
                baseEditedAt: previous != nil ? previous!.baseEditedAt : message.editedAt,conversationId: message.conversationId)
            let scope = Self.localEditKey(owner: owner,id: message.id)
            let raw = String(decoding: try JSONEncoder().encode(value), as: UTF8.self)
            var checkpoint: PulseDraftCheckpointJournal.Snapshot? = nil
            try dbQueue.write { db in
                guard try !Self.dmRetired(db, message.conversationId) else {
                    memory = nil
                    throw CocoaError(.userCancelled)
                }
                memory = value
                checkpoint = try? draftCheckpoints.write(scope,text: raw)
                try Self.putLocalEdit(db,owner: owner,id: message.id,value: value)
                try self.acknowledgeDraftCheckpoint(db,scope: scope)
            }
            if let checkpoint { try? draftCheckpoints.remove(scope,id: checkpoint.id) }
            memory = nil
        }
    }
    func recoveredComposerEdit(owner: String, id: String, room: String? = nil) throws -> String? {
        guard composerOwner == nil || composerOwner == owner else { throw CocoaError(.coderInvalidValue) }
        return try draftFence.withEditSnapshot(Self.localEditKey(owner: owner,id: id)) { memory in
            try dbQueue.read { db in
                if let room, try Self.dmRetired(db, room) { return nil }
                if let local = try memory ?? self.recoveryLocalEdit(db,owner: owner,id: id) {
                    let cached = try String.fetchOne(db, sql: "SELECT conversationId FROM message WHERE id=? AND authorId=?", arguments: [id,owner])
                    guard let target = local.conversationId ?? cached ?? room,
                          (room == nil || room == target), (cached == nil || cached == target),
                          try !Self.dmRetired(db, target) else { return nil }
                    return local.text
                }
                let key = Self.composerKey(owner: owner,kind: "edit",target: id,root: nil)
                guard let intent = try Self.composer(db,key:key) ?? Self.composer(db,key:Self.heldComposer(key)),
                      intent.owner == owner, (room == nil || room == intent.conversationId),
                      try !Self.dmRetired(db,intent.conversationId) else { return nil }
                return intent.text
            }
        }
    }

}

extension PulseStore {
    func hasComposerDraft(owner: String, room: String, root: String?) throws -> Bool {
        try dbQueue.read { db in
            let key = Self.composerKey(owner: owner,kind: "draft",target: room,root: root)
            return try Bool.fetchOne(db,sql: "SELECT EXISTS(SELECT 1 FROM wave7Cache WHERE key IN (?,?))",arguments: [key,Self.heldComposer(key)]) ?? false
        }
    }
    func importComposerDraft(_ state: PulseComposerReceipt, token: PulseDraftConsumption, previous: String?) throws -> Bool {
        guard state.kind == "draft", state.targetId == token.conversationId, state.rootId == token.parentId,
              composerOwner == nil || composerOwner == state.userId else { throw CocoaError(.coderInvalidValue) }
        return try draftFence.removeIfCurrent(token.storageKey,expected: token.revision) {
            try dbQueue.write { db in
                let key = Self.composerKey(owner: state.userId,kind: "draft",target: state.targetId,root: state.rootId)
                guard try recoverableDraftCheckpoint(db, room: token.storageKey) == nil else { return false }
                guard try Self.composer(db,key: key) == nil, try Self.composer(db,key: Self.heldComposer(key)) == nil else { return false }
                let current = try String.fetchOne(db,sql: "SELECT text FROM draft WHERE conversationId=?",arguments: [token.storageKey])
                guard current == previous else { return false }
                try db.execute(sql: "INSERT INTO draft(conversationId,text,updatedAt) VALUES(?,?,?) ON CONFLICT(conversationId) DO UPDATE SET text=excluded.text,updatedAt=excluded.updatedAt",arguments: [token.storageKey,state.text,PulseOutboxClock.now()])
                try Self.recordComposerBaseline(db,receipt: state)
                return true
            }
        }
    }
}

extension PulseStore {
    private static func scheduledCommand(_ db: Database, key: String) throws -> PulseScheduledCommand? {
        guard let raw = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [key]) else { return nil }
        let value = try JSONDecoder().decode(PulseScheduledCommand.self,from: Data(raw.utf8))
        guard ["create","cancel"].contains(value.kind), !value.owner.isEmpty, !value.clientId.isEmpty,
              key == value.key || key == value.heldKey else { throw CocoaError(.coderInvalidValue) }
        return value
    }
    private static func purgeRetiredSchedules(_ db: Database, owner: String, room: String) throws {
        let types = ["composer-schedule", "composer-schedule-blocked", "composer-schedule-reference", "composer-schedule-ack"]
        for type in types {
            let prefix = "\(type):v1|\(owner)|"
            var cursor = ""
            while true {
                let rows = try Row.fetchAll(db, sql: """
                    SELECT key,json FROM wave7Cache WHERE substr(key,1,length(?))=? AND key>? ORDER BY key LIMIT 100
                    """, arguments: [prefix,prefix,cursor])
                for row in rows {
                    let key: String = row["key"], json: String = row["json"]
                    cursor = key
                    let matches: Bool
                    if type == "composer-schedule-ack" {
                        let ack = try? JSONDecoder().decode(PulseScheduledCommandAck.self, from: Data(json.utf8))
                        matches = ack?.owner == owner && ack?.item?.conversationId == room
                    } else {
                        let command = try? JSONDecoder().decode(PulseScheduledCommand.self, from: Data(json.utf8))
                        matches = command?.owner == owner && command?.conversationId == room
                    }
                    if matches { try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: [key]) }
                }
                if rows.count < 100 { break }
            }
        }
        try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?", arguments: ["composer-schedule-head:v1|\(owner)|\(room)"])
    }

    private static func putScheduledCommand(_ db: Database, command: PulseScheduledCommand, held: Bool = false) throws {
        if !command.conversationId.isEmpty, try dmRetired(db,command.conversationId) {
            throw CocoaError(.userCancelled)
        }
        let json = String(decoding: try JSONEncoder().encode(command),as: UTF8.self)
        let prefix = "composer-schedule:v1|\(command.owner)|"
        let order = try Double.fetchOne(db,sql: "SELECT COALESCE(MAX(updatedAt),0)+1 FROM wave7Cache WHERE substr(key,1,length(?))=?",arguments: [prefix,prefix]) ?? 1
        try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt",arguments: [held ? command.heldKey : command.key,json,order])
    }
    func stageScheduledCommand(_ command: PulseScheduledCommand) throws {
        guard composerOwner == nil || composerOwner == command.owner else { throw CocoaError(.coderInvalidValue) }
        try dbQueue.write { db in
            if !command.conversationId.isEmpty, try Self.dmRetired(db,command.conversationId) { throw CocoaError(.userCancelled) }
            if let json = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [command.ackKey]) {
                try JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(json.utf8)).validate(command); return
            }
            let previous = try Self.scheduledCommand(db,key: command.key) ?? Self.scheduledCommand(db,key: command.heldKey)
            guard previous == nil || previous!.sameInstructions(command) else { throw CocoaError(.coderInvalidValue) }
            if command.kind == "create" {
                if previous == nil, try Self.composerTreatment(db,
                    key: Self.composerTreatmentKey(owner: command.owner, room: command.conversationId)) != nil {
                    throw PulseAPIClient.Failure(kind: .validation,
                        message: "Remove the prepared treatment before scheduling plain text.")
                }
                try Self.requireResolvedMaskStart(db, owner: command.owner, room: command.conversationId)
                if previous == nil {
                    try Self.requireKnownOwnMaskResolvedForNamedSend(db, owner: command.owner, room: command.conversationId)
                }
                let prior = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [command.headKey])
                guard prior == nil || prior == command.clientId else {
                    throw PulseAPIClient.Failure(kind: .validation,message: "An earlier schedule in this chat still needs confirmation. Resolve it in Drafts & outbox before choosing another time.")
                }
                try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json",arguments: [command.headKey,command.clientId])
            }
            try Self.putScheduledCommand(db,command: command)
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [command.heldKey])
        }
    }
    func scheduledCommandResult(_ command: PulseScheduledCommand) throws -> String? {
        try dbQueue.read { db in
            if !command.conversationId.isEmpty, try Self.dmRetired(db,command.conversationId) { return nil }
            guard let json = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [command.ackKey]) else { return nil }
            let receipt = try JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(json.utf8)); try receipt.validate(command)
            if command.kind == "cancel" { return "cancelled" }
            guard let item = receipt.item else { throw CocoaError(.coderInvalidValue) }
            let restored = WireScheduledItem(id: item.id,conversationId: item.conversationId,content: command.text,scheduledAt: item.scheduledAt,
                sentAt: item.sentAt,cancelledAt: item.cancelledAt,cancelledReason: item.cancelledReason,creationClientId: command.clientId)
            return String(decoding: try JSONEncoder().encode(restored),as: UTF8.self)
        }
    }
    func pendingSchedules(owner: String) throws -> Int {
        try dbQueue.read { db in
            let prefix = "composer-schedule:v1|\(owner)|"
            return try Int.fetchOne(db,sql: "SELECT COUNT(*) FROM wave7Cache WHERE substr(key,1,length(?))=?",arguments: [prefix,prefix]) ?? 0
        }
    }
    func scheduledCommandPage(owner: String) throws -> [PulseScheduledCommand] {
        try dbQueue.write { db in
            let prefix = "composer-schedule:v1|\(owner)|"
            let rows = try Row.fetchAll(db,sql: "SELECT key,json,updatedAt FROM wave7Cache WHERE substr(key,1,length(?))=? ORDER BY updatedAt,key LIMIT 100",arguments: [prefix,prefix])
            var commands: [PulseScheduledCommand] = []
            for row in rows {
                let key: String = row["key"], json: String = row["json"]
                let decoded: PulseScheduledCommand?
                do { decoded = try Self.scheduledCommand(db,key:key) }
                catch {
                    let held = key.replacingOccurrences(of: "composer-schedule:",with: "composer-schedule-blocked:")
                    let order: Double = row["updatedAt"]
                    try db.execute(sql: "INSERT OR IGNORE INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?)",arguments: [held,json,order])
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [key,json])
                    continue
                }
                guard let value = decoded else { continue }
                if !value.conversationId.isEmpty, try Self.dmRetired(db,value.conversationId) {
                    try Self.purgeRetiredSchedules(db,owner:owner,room:value.conversationId)
                } else { commands.append(value) }
            }
            return commands
        }
    }
    private static func scheduledCreationReference(owner: String, id: String) -> String { "composer-schedule-reference:v1|\(owner)|\(id)" }
    private static func releaseScheduledHead(_ db: Database, owner: String, id: String, cancelled: Bool = false) throws {
        let key = scheduledCreationReference(owner: owner,id: id)
        guard let raw = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [key]) else { return }
        let reference = try JSONDecoder().decode(PulseScheduledCommand.self,from: Data(raw.utf8))
        guard reference.owner == owner, reference.kind == "create", !reference.conversationId.isEmpty else { throw CocoaError(.coderInvalidValue) }
        if cancelled, let accepted = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [reference.ackKey]) {
            var receipt = try JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(accepted.utf8))
            guard receipt.owner == owner, receipt.clientId == reference.clientId, receipt.kind == "create" else { throw CocoaError(.coderInvalidValue) }
            receipt.cancelled = true
            let json = String(decoding: try JSONEncoder().encode(receipt),as: UTF8.self)
            try db.execute(sql: "UPDATE wave7Cache SET json=? WHERE key=?",arguments: [json,reference.ackKey])
        }
        try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [reference.headKey,reference.clientId])
        if cancelled { try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [key,raw]) }
    }
    func finishScheduledCommand(_ command: PulseScheduledCommand, result: String) throws {
        try dbQueue.write { db in
            if !command.conversationId.isEmpty, try Self.dmRetired(db,command.conversationId) { return }
            guard let current = try Self.scheduledCommand(db,key: command.key), current.sameInstructions(command) else { return }
            let item: WireScheduledItem?
            if command.kind == "create" {
                let original = try JSONDecoder().decode(WireScheduledItem.self,from: Data(result.utf8))
                guard !original.id.isEmpty, original.conversationId == command.conversationId,
                      original.creationClientId == command.clientId,
                      original.content.utf16.elementsEqual(command.text.utf16),
                      let expected = PulseFormat.date(command.scheduledAt), let actual = PulseFormat.date(original.scheduledAt),
                      abs(expected.timeIntervalSince(actual)) < 0.001,
                      original.sentAt == nil, original.cancelledAt == nil, original.cancelledReason == nil else { throw CocoaError(.coderInvalidValue) }
                item = WireScheduledItem(id: original.id,conversationId: original.conversationId,content: "",scheduledAt: original.scheduledAt,
                    sentAt: original.sentAt,cancelledAt: original.cancelledAt,cancelledReason: original.cancelledReason,creationClientId: command.clientId)
            } else {
                guard command.kind == "cancel", result == "cancelled" else { throw CocoaError(.coderInvalidValue) }
                item = nil
            }
            let receipt = PulseScheduledCommandAck(owner: command.owner,clientId: command.clientId,kind: command.kind,requestHash: command.requestHash,item: item)
            let json = String(decoding: try JSONEncoder().encode(receipt),as: UTF8.self)
            try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json",arguments: [command.ackKey,json,Date().timeIntervalSince1970])
            if let item {
                var reference = command; reference.text = ""; reference.scheduledAt = ""; reference.notice = nil
                let raw = String(decoding: try JSONEncoder().encode(reference),as: UTF8.self)
                try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json",arguments: [Self.scheduledCreationReference(owner: command.owner,id: item.id),raw])
            } else if command.kind == "cancel" { try Self.releaseScheduledHead(db,owner: command.owner,id: command.clientId,cancelled: true) }
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [command.key])
        }
    }
    func acknowledgeScheduledCommand(_ item: WireScheduledItem, owner: String) throws {
        guard composerOwner == nil || composerOwner == owner, let id = item.creationClientId else { throw CocoaError(.coderInvalidValue) }
        let command = PulseScheduledCommand(owner: owner,clientId: id,kind: "create",conversationId: item.conversationId)
        try dbQueue.write { db in
            guard let raw = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [command.ackKey]) else { throw CocoaError(.coderInvalidValue) }
            let receipt = try JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(raw.utf8))
            guard receipt.owner == owner, receipt.clientId == id, receipt.kind == "create",
                  receipt.item?.id == item.id, receipt.item?.conversationId == item.conversationId else { throw CocoaError(.coderInvalidValue) }
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [command.headKey,id])
            try Self.releaseScheduledHead(db,owner: owner,id: item.id)
        }
    }
    func deferScheduledCommand(_ command: PulseScheduledCommand, notice: String? = nil) throws {
        try dbQueue.write { db in
            guard var current = try Self.scheduledCommand(db,key: command.key), current.sameInstructions(command) else { return }
            current.notice = notice
            try Self.putScheduledCommand(db,command: current,held: notice != nil)
            if notice != nil { try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [command.key]) }
        }
    }
}

extension PulseStore {
    func preserveDetachedDraft(text: String, id: UUID, room: String, root: String?) throws {
        let key = "composer-detached:v1|\(composerOwner ?? "local")|\(id.uuidString)"
        let json = String(decoding: try JSONEncoder().encode(PulseDetachedDraft(conversationId: room, rootId: root, text: text)), as: UTF8.self)
        var checkpoint: PulseDraftCheckpointJournal.Snapshot? = nil
        try dbQueue.write { db in
            guard try !Self.dmRetired(db, room) else { throw CocoaError(.userCancelled) }
            checkpoint = try? draftCheckpoints.write(key, text: json)
            try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET json=excluded.json,updatedAt=excluded.updatedAt", arguments: [key,json,Date().timeIntervalSince1970])
            if let checkpoint {
                try db.execute(sql: "INSERT INTO wave7Cache(key,json,updatedAt) VALUES(?,?,0) ON CONFLICT(key) DO UPDATE SET json=excluded.json", arguments: [draftCheckpoints.receiptKey(key),checkpoint.id.uuidString])
            }
        }
        if let checkpoint { try? draftCheckpoints.remove(key,id: checkpoint.id) }
    }
    private static func recoveryVersion(_ json: String) -> String { SHA256.hash(data: Data(json.utf8)).map { String(format: "%02x",$0) }.joined() }
    func composerRecoveryPage(owner: String, after: String? = nil) throws -> PulseComposerRecoveryPage {
        guard composerOwner == nil || composerOwner == owner else { throw CocoaError(.coderInvalidValue) }
        _ = try pruneConsumedDraftCheckpoints()
        let pattern = owner.map { $0 == "[" ? "[[]" : $0 == "*" ? "[*]" : $0 == "?" ? "[?]" : String($0) }.joined()
        return try dbQueue.read { db in
            let patterns = ["composer-intent","composer-blocked","composer-local-edit","composer-schedule","composer-schedule-blocked","composer-schedule-ack","composer-detached"].map { "\($0):v1|\(pattern)|*" }
            let rows = try Row.fetchAll(db,sql: "SELECT key,json FROM wave7Cache WHERE key>? AND (key GLOB ? OR key GLOB ? OR key GLOB ? OR key GLOB ? OR key GLOB ? OR key GLOB ? OR key GLOB ?) ORDER BY key LIMIT 101",arguments: StatementArguments([after ?? ""] + patterns))
            let items = rows.prefix(100).compactMap { row -> PulseComposerRecovery? in
                let key: String = row["key"], json: String = row["json"]
                let version = Self.recoveryVersion(json)
                do {
                    if key.hasPrefix("composer-detached:") {
                        let value = try JSONDecoder().decode(PulseDetachedDraft.self,from: Data(json.utf8))
                        guard try !Self.dmRetired(db,value.conversationId) else { return nil }
                        return PulseComposerRecovery(id: key,version: version,kind: "Other window draft",targetId: value.rootId ?? value.conversationId,conversationId: value.conversationId,text: value.text,notice: "Another window owns the active draft. This copy was saved separately and was not sent. Copy it before replacing the active draft.")
                    }
                    if key.hasPrefix("composer-local-edit:") {
                        let value = try JSONDecoder().decode(PulseComposerLocalEdit.self,from: Data(json.utf8))
                        let id = String(key.dropFirst("composer-local-edit:v1|\(owner)|".count))
                        guard let room = try Self.draftRecoveryRoom(db,key:key,json:json,owner:owner),
                              try !Self.dmRetired(db,room) else { return nil }
                        return PulseComposerRecovery(id: key,version: version,kind: "Unsubmitted edit",targetId: id,conversationId: room,text: value.text,notice: "Kept on this device. Reopen the message to edit; typing is never sent automatically.")
                    }
                    if key.hasPrefix("composer-schedule-ack:") {
                        let receipt = try JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(json.utf8))
                        guard receipt.owner == owner, receipt.version == 1 else { throw CocoaError(.coderInvalidValue) }
                        let value = receipt.item
                        return PulseComposerRecovery(id: key,version: version,kind: "Schedule receipt",targetId: value?.id ?? "",conversationId: value?.conversationId ?? "",text: value?.content ?? "",notice: receipt.cancelled == true ? "This scheduled creation was cancelled. It will not send." : value.map { "Scheduled for \($0.scheduledAt). Check Scheduled messages for its current status." } ?? "Cancellation was confirmed.")
                    }
                    if key.hasPrefix("composer-schedule") {
                        let value = try JSONDecoder().decode(PulseScheduledCommand.self,from: Data(json.utf8))
                        guard value.owner == owner else { throw CocoaError(.coderInvalidValue) }
                        return PulseComposerRecovery(id: key,version: version,kind: value.kind == "cancel" ? "Pending cancellation" : "Pending schedule",targetId: value.clientId,conversationId: value.conversationId,text: value.text,
                            notice: value.kind == "cancel" ? (value.notice ?? "NOT cancelled yet. It may still send before cancellation arrives.")
                                : "Original time: \(value.scheduledAt). " + (value.notice ?? "Not confirmed. The original instructions will be retried."),canRetry: key.hasPrefix("composer-schedule-blocked:"))
                    }
                    let value = try Self.decodeComposer(json,key: key)
                    guard value.owner == owner else { throw CocoaError(.coderInvalidValue) }
                    return PulseComposerRecovery(id: key,version: version,kind: value.kind == "edit" ? "Saved edit" : value.rootId == nil ? "Draft mirror" : "Thread draft",targetId: value.targetId,conversationId: value.conversationId,text: value.text,
                        notice: value.blocked ?? "Waiting for server confirmation.",canRetry: value.blocked != nil,canReplace: value.blocked != nil && value.flight == nil)
                } catch { return PulseComposerRecovery(id: key,version: version,kind: "Unreadable recovery",targetId: "",conversationId: "",text: "",notice: "Original recovery bytes are kept on this device. Nothing has been sent or discarded.") }
            }
            return PulseComposerRecoveryPage(items: items,nextCursor: rows.count > 100 ? rows[99]["key"] : nil)
        }
    }
    private static func recoveryJSON(_ db: Database, row: PulseComposerRecovery, owner: String) throws -> String {
        guard ["composer-intent","composer-blocked","composer-local-edit","composer-schedule","composer-schedule-blocked","composer-schedule-ack","composer-detached"].contains(where: { row.id.hasPrefix("\($0):v1|\(owner)|") }),
              let json = try String.fetchOne(db,sql: "SELECT json FROM wave7Cache WHERE key=?",arguments: [row.id]),
              Self.recoveryVersion(json) == row.version else { throw CocoaError(.fileReadUnknown) }
        if row.id.hasPrefix("composer-local-edit:") || row.id.hasPrefix("composer-detached:") {
            guard let room = try draftRecoveryRoom(db,key:row.id,json:json,owner:owner),
                  try !dmRetired(db,room) else { throw CocoaError(.userCancelled) }
        }
        return json
    }
    func recoveryIntent(_ row: PulseComposerRecovery, owner: String) throws -> PulseComposerIntent {
        try dbQueue.read { db in
            let value = try Self.decodeComposer(Self.recoveryJSON(db,row: row,owner: owner),key: row.id)
            guard value.owner == owner, row.id.hasPrefix("composer-blocked:"), value.flight == nil else { throw CocoaError(.coderInvalidValue) }
            return value
        }
    }
    func recoverComposer(_ row: PulseComposerRecovery, owner: String, action: String, state: PulseComposerReceipt? = nil) throws {
        guard composerOwner == nil || composerOwner == owner else { throw CocoaError(.coderInvalidValue) }
        try draftFence.withEditSnapshot(row.id) { memory in
          if action == "remove", row.id.hasPrefix("composer-local-edit:"), memory != nil { throw CocoaError(.fileWriteUnknown) }
          try dbQueue.write { db in
            let json = try Self.recoveryJSON(db,row: row,owner: owner)
            if action == "remove" {
                if row.id.hasPrefix("composer-local-edit:") {
                    if let snapshot = try recoverableDraftCheckpoint(db, room: row.id), snapshot.text != json {
                        throw CocoaError(.fileWriteUnknown) // A newer failed write must be recovered first.
                    }
                    try acknowledgeDraftCheckpoint(db, scope: row.id)
                }
                if row.id.hasPrefix("composer-schedule:") || row.id.hasPrefix("composer-schedule-blocked:"),
                   let command = try? JSONDecoder().decode(PulseScheduledCommand.self,from: Data(json.utf8)), command.owner == owner, command.kind == "create" {
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [command.headKey,command.clientId])
                }
                if row.id.hasPrefix("composer-schedule-ack:"),
                   let receipt = try? JSONDecoder().decode(PulseScheduledCommandAck.self,from: Data(json.utf8)),
                   receipt.owner == owner, receipt.kind == "create", let item = receipt.item {
                    let command = PulseScheduledCommand(owner: owner,clientId: receipt.clientId,kind: "create",conversationId: item.conversationId)
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [command.headKey,command.clientId])
                    try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [Self.scheduledCreationReference(owner: owner,id: item.id)])
                }
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key=? AND json=?",arguments: [row.id,json]); return
            }
            if row.id.hasPrefix("composer-schedule-blocked:"), action == "retry" {
                var command = try JSONDecoder().decode(PulseScheduledCommand.self,from: Data(json.utf8))
                guard command.owner == owner else { throw CocoaError(.coderInvalidValue) }
                command.notice = nil
                try Self.putScheduledCommand(db,command: command)
                try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [row.id]); return
            }
            guard row.id.hasPrefix("composer-blocked:"), ["replace","retry"].contains(action) else { throw CocoaError(.coderInvalidValue) }
            var value = try Self.decodeComposer(json,key: row.id)
            guard value.owner == owner else { throw CocoaError(.coderInvalidValue) }
            if action == "replace" {
                guard value.flight == nil, let state else { throw CocoaError(.coderInvalidValue) }
                try state.validate(value)
                value.desiredId = UUID().uuidString.lowercased(); value.baseText = state.text; value.baseEditedAt = state.editedAt; value.baseRevision = state.revision
                try Self.recordComposerBaseline(db,receipt: state)
            }
            value.blocked = nil
            try Self.putComposer(db,key: Self.composerKey(value),value: value)
            try db.execute(sql: "DELETE FROM wave7Cache WHERE key=?",arguments: [row.id])
          }
        }
    }
}
