import Foundation

/// Paging follows raw server rows, including replies hidden from the main river.
struct PulseHistoryCursor: Equatable {
    let createdAt: String
    let id: String

    static func oldest(_ rows: [WireChatMessage]) -> PulseHistoryCursor? {
        rows.filter { !$0.id.hasPrefix("local_") }.map {
            PulseHistoryCursor(createdAt: $0.createdAt, id: $0.id)
        }.min { $0.precedes($1) }
    }

    /// Cache reads are bounded, but a mounted paginated river may contain much
    /// older rows. Reconcile those too (including exact Seen after mark-all).
    static func reconciliationStart(cached: [WireChatMessage], displayed: [WireChatMessage]) -> String? {
        oldest(cached + displayed)?.createdAt
    }

    func precedes(_ other: PulseHistoryCursor) -> Bool {
        let left = Self.position(createdAt)
        let right = Self.position(other.createdAt)
        if left.second != right.second { return left.second < right.second }
        if left.nanosecond != right.nanosecond { return left.nanosecond < right.nanosecond }
        return id < other.id
    }

    /// SQL orders by the full RFC3339 position, not its display timestamp.
    /// Keep the fraction separately so messages arriving within one formatter
    /// tick still agree with the server's (created_at, id) boundary.
    private static func position(_ value: String) -> (second: Date, nanosecond: Int) {
        guard let dot = value.firstIndex(of: ".") else {
            return (PulseFormat.date(value) ?? .distantPast, 0)
        }
        let tail = value[value.index(after: dot)...]
        let digits = tail.utf8.prefix { (48...57).contains($0) }
        guard (1...9).contains(digits.count),
              let zone = String(tail.dropFirst(digits.count)).first, zone == "Z" || zone == "+" || zone == "-",
              let second = PulseFormat.date(String(value[..<dot]) + String(tail.dropFirst(digits.count))) else {
            return (.distantPast, 0)
        }
        var fraction = digits.reduce(0) { $0 * 10 + Int($1 - 48) }
        for _ in digits.count..<9 { fraction *= 10 }
        return (second, fraction)
    }
}

/// A late latest-page response must not rewind a page consumed by the reader.
/// Cursor and exhaustion are one state; even an empty page advances the revision.
struct PulseHistoryWindow {
    private(set) var cursor: PulseHistoryCursor?
    private(set) var hasMore = false
    private(set) var revision: UInt64 = 0

    // No cursor means no proven history boundary: an explicit jump may fetch
    // the latest page, including after an empty/offline initial load.
    var canExpandForJump: Bool { cursor == nil || hasMore }

    mutating func invalidateSeed() { revision &+= 1 }

    mutating func record(cursor: PulseHistoryCursor?, hasMore: Bool) {
        self.cursor = cursor
        self.hasMore = hasMore
        invalidateSeed()
    }

    @discardableResult
    mutating func seed(cursor: PulseHistoryCursor?, hasMore: Bool, ifUnchanged ticket: UInt64) -> Bool {
        guard revision == ticket else { return false }
        record(cursor: cursor, hasMore: hasMore)
        return true
    }
}


/// A bounded fresh projection; it does not fetch reply bodies or alter pagination.
@MainActor
enum PulseThreadCountPolling {
    static func recentRoots(_ rows: [WireChatMessage], visible: Set<String> = [], includeDeleted: Bool = false) -> [String] {
        let now = Date()
        let live = rows.filter {
            $0.parentId == nil && (includeDeleted || $0.deletedAt == nil) && !$0.id.hasPrefix("local_") &&
                PulseRemediationLogic.isAlive($0.expiresAt, now: now)
        }
        let prioritized = live.filter { visible.contains($0.id) } + Array(live.suffix(36))
        var unique = Set<String>()
        return Array(prioritized.map(\.id).filter { unique.insert($0).inserted }.prefix(48))
    }

    static func run(room: String, roots: [String], session: PulseSession,
                    current: () -> Bool, publish: ([String: Int]) -> Void) async {
        guard !roots.isEmpty, let store = session.store else { return }
        let epoch = session.sessionGeneration, client = session.api
        func valid() -> Bool {
            !Task.isCancelled && current() && session.ready && session.isForeground &&
                session.ownsSignedRoomRead(client, generation: epoch, store: store)
        }
        do { try await Task.sleep(nanoseconds: 380_000_000) } catch { return }
        while valid() {
            var wait = 8_000
            let began = ProcessInfo.processInfo.systemUptime
            do {
                let fresh = try await client.threadCounts(room: room, roots: roots)
                guard valid() else { return }
                let transit = Int((ProcessInfo.processInfo.systemUptime - began) * 1_000)
                let lifetime = max(0, fresh.validForMs - transit)
                publish(lifetime < 500 ? [:] : fresh.counts)
                wait = max(500, lifetime)
            } catch {
                guard valid() else { return }
                publish([:])
                if let failure = error as? PulseAPIClient.Failure,
                   [401, 403, 404, 410].contains(failure.status ?? 0) { return }
            }
            do { try await Task.sleep(nanoseconds: UInt64(wait) * 1_000_000) } catch { return }
            if valid() { publish([:]) }
        }
    }
}
