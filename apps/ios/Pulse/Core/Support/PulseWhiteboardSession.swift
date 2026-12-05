import Foundation
import Combine

/// One screen-owned worker serializes snapshot, upload, Undo and Clear. Draft
/// writes are synchronous on MainActor, never queued behind the HTTP request.
@MainActor
final class PulseWhiteboardSession: ObservableObject {
    @Published private(set) var remote: [WireWhiteboardStroke] = []
    @Published private(set) var pending: [WireWhiteboardStrokePost] = []
    @Published private(set) var ready = false
    @Published private(set) var busy = false
    @Published private(set) var error: String?
    @Published private(set) var canDraw = true
    @Published private(set) var canClear = true
    @Published private(set) var clearReview: ClearReview?
    struct ClearReview: Equatable { let resetAt: Int64; let version: Int64? }
    private let key: String
    private let viewerId: String
    private let defaults: UserDefaults
    private let load: () async throws -> WireWhiteboardPage
    private let post: ([WireWhiteboardStrokePost]) async throws -> WireWhiteboardPostResult
    private let undo: () async throws -> Void
    private let clear: () async throws -> WireWhiteboardClearResult
    private let isBound: () -> Bool
    private let reviewedUndo: ((String, Int64) async throws -> Void)?
    private let reviewedClear: ((Int64, Int64) async throws -> WireWhiteboardClearResult)?
    private var epoch: Int64 = 0
    private var runID: UUID?
    private enum Command { case undo(String?, ClearReview?), clear(ClearReview?) }
    private var command: Command?

    init(conversationId: String, viewerId: String, defaults: UserDefaults = .standard,
         load: @escaping () async throws -> WireWhiteboardPage,
         post: @escaping ([WireWhiteboardStrokePost]) async throws -> WireWhiteboardPostResult,
         undo: @escaping () async throws -> Void,
         clear: @escaping () async throws -> WireWhiteboardClearResult,
         gateway: String? = nil, isBound: @escaping () -> Bool = { true },
         reviewedUndo: ((String, Int64) async throws -> Void)? = nil,
         reviewedClear: ((Int64, Int64) async throws -> WireWhiteboardClearResult)? = nil) {
        self.key = (gateway.map { "gateway:\($0.utf8.count):\($0):" } ?? "") + "account:\(viewerId):room:\(conversationId)"
        self.viewerId = viewerId; self.defaults = defaults
        self.load = load; self.post = post; self.undo = undo; self.clear = clear
        self.isBound = isBound; self.reviewedUndo = reviewedUndo; self.reviewedClear = reviewedClear
    }

    static func signed(room: String, session: PulseSession) -> PulseWhiteboardSession {
        let api = session.api, epoch = session.sessionGeneration
        var previous: WireWhiteboardPage?
        func current() -> Bool {
            !Task.isCancelled && session.sessionGeneration == epoch && session.viewer?.id == api.userId &&
                session.api.baseURL == api.baseURL && session.api.authToken == api.authToken && api.authToken?.isEmpty == false
        }
        return PulseWhiteboardSession(conversationId: room, viewerId: api.userId,
            load: {
                let page = try await api.whiteboardSnapshot(conversationId: room, previous: previous)
                guard current() else { throw CancellationError() }
                previous = page
                return page
            },
            post: { try await api.postWhiteboardStrokes(conversationId: room, strokes: $0) },
            undo: {
                let receipt = try await api.undoWhiteboardStroke(conversationId: room)
                guard receipt.success == true else { throw BoardError.invalidAck }
            },
            clear: { try await api.clearWhiteboard(conversationId: room) },
            gateway: api.baseURL.absoluteString, isBound: current,
            reviewedUndo: { stroke, reset in try await api.undoReviewedWhiteboard(conversationId: room, stroke: stroke, resetAt: reset) },
            reviewedClear: { version, reset in try await api.clearWhiteboard(conversationId: room, version: version, resetAt: reset) })
    }

    private func current(_ id: UUID) throws {
        try Task.checkCancellation()
        guard runID == id, isBound() else { throw CancellationError() }
    }
    private func drafts() -> [WireWhiteboardStrokePost] {
        PulseWhiteboardDraft.strokes(conversationId: key, defaults: defaults)
    }
    private func store(_ strokes: [WireWhiteboardStrokePost]) {
        PulseWhiteboardDraft.replaceAll(conversationId: key, strokes: strokes, defaults: defaults)
        pending = strokes
    }

    func run() async {
        guard isBound() else { error = "Reopen the original signed-in board."; return }
        let id = UUID()
        runID = id
        pending = PulseWhiteboardDraft.strokes(conversationId: key, defaults: defaults)
        defer { if runID == id { stop() } }
        while !Task.isCancelled && runID == id && isBound() {
            do {
                if let action = command {
                    command = nil
                    switch action {
                    case .undo(let stroke, let review):
                        if let review, review.version != nil {
                            guard let stroke, let reviewedUndo else { throw BoardError.invalidAck }
                            try await reviewedUndo(stroke, review.resetAt)
                        } else { try await undo() }
                        try current(id)
                    case .clear(let review):
                        let result: WireWhiteboardClearResult
                        if let review, let version = review.version {
                            guard let reviewedClear else { throw BoardError.invalidAck }
                            result = try await reviewedClear(version, review.resetAt)
                        } else {
                            guard clearReview?.version == nil else { throw BoardError.invalidAck }
                            result = try await clear()
                        }
                        try current(id)
                        guard result.success == true, result.reset == true, let at = result.at else { throw BoardError.invalidAck }
                        epoch = at
                        store(drafts().filter { ($0.baseResetAt ?? -1) >= at })
                        remote = []
                    }
                    busy = false
                }
                let page = try await load()
                try current(id)
                if page.operationsVersion != 1 || page.complete == false { ready = false }
                guard page.operationsVersion == 1 else { throw BoardError.upgrade }
                guard page.complete != false else { throw BoardError.incomplete }
                epoch = page.resetAt ?? 0
                let snapshot = page.strokes ?? []
                let ids = Set(snapshot.map(\.id))
                let confirmed = Set(snapshot.filter { $0.userId == viewerId }.compactMap(\.clientId))
                // Only operation identity can prove delivery. Identical geometry
                // from another person (or another intentional stroke) cannot.
                pending = drafts()
                let retained = pending.filter { stroke in
                    guard let op = stroke.clientId, let base = stroke.baseResetAt else { return true }
                    return base >= epoch && !confirmed.contains(op) && !ids.contains("wb:\(viewerId):\(op)")
                }
                if retained != pending { store(retained) }
                var seen = Set<String>()
                remote = snapshot.filter { seen.insert($0.id).inserted }
                canDraw = page.canDraw ?? true
                canClear = page.canClear ?? true
                clearReview = ClearReview(resetAt: epoch, version: page.boardVersion)
                ready = true
                error = pending.contains { $0.clientId == nil || $0.baseResetAt == nil }
                    ? "Older drafts retained locally; their delivery state is unknown." : nil
                // A Clear/Undo requested during GET takes priority over new uploads.
                if command == nil && canDraw {
                    let batch = Array(pending.filter { $0.clientId != nil && $0.baseResetAt == epoch }.prefix(20))
                    if !batch.isEmpty {
                        let ack = try await post(batch)
                        try current(id)
                        let operations = batch.compactMap(\.clientId)
                        let expected = batch.map { "wb:\(viewerId):\($0.clientId!)" }
                        guard let ids = ack.ids else { throw BoardError.invalidAck }
                        if page.boardVersion != nil {
                            guard ack.clientIds == operations, ids.count == batch.count, Set(ids).count == ids.count else { throw BoardError.invalidAck }
                        } else if ids != expected { throw BoardError.invalidAck }
                        let retired = Set(ack.retiredClientIds ?? [])
                        let sent = Set(operations)
                        store(drafts().filter { $0.clientId.map { !sent.contains($0) } ?? true })
                        // Preserve acknowledged ink until the next full snapshot.
                        for (index, stroke) in batch.enumerated() where !retired.contains(operations[index]) && !remote.contains(where: { $0.id == ids[index] }) {
                            remote.append(WireWhiteboardStroke(id: ids[index], userId: viewerId, color: stroke.color,
                                width: stroke.width, points: stroke.points, createdAt: nil))
                        }
                    }
                }
            } catch is CancellationError { break }
            catch {
                guard runID == id, !Task.isCancelled else { break }
                busy = command != nil
                ready = false; remote = []; clearReview = nil
                self.error = "Whiteboard operation failed; saved drafts were retained. \(error.localizedDescription)"
            }
            do { try await Task.sleep(nanoseconds: 2_500_000_000) } catch { break }
        }
    }

    func stop() { runID = nil; command = nil; busy = false; ready = false; remote = []; clearReview = nil }

    func draw(color: String, width: Double, points: [[Double]]) {
        guard ready, !busy, canDraw, runID != nil, isBound(), pending.count < 160 else { return }
        let normalized = Self.normalizedPoints(points)
        guard normalized.count >= 2 else { return }
        let stroke = WireWhiteboardStrokePost(color: color, width: width, points: normalized,
            clientId: UUID().uuidString, baseResetAt: epoch)
        store(drafts() + [stroke])
    }
    func undoMine() {
        guard ready, !busy, canDraw, pending.isEmpty, isBound() else { return }
        let own = remote.last(where: { $0.userId == viewerId })
        guard clearReview?.version == nil || own != nil else { return }
        command = .undo(own?.id, clearReview); busy = true
    }
    func clearBoard(_ review: ClearReview? = nil) {
        guard ready, !busy, canClear, isBound() else { return }
        command = .clear(review ?? clearReview); busy = true
    }

    nonisolated static func normalizedPoints(_ raw: [[Double]]) -> [[Double]] {
        var points = raw.filter { $0.count >= 2 && $0[0].isFinite && $0[1].isFinite }
            .map { [min(max($0[0], 0), 1), min(max($0[1], 0), 1)] }
        if points.count == 1 { points.append(points[0]) } // stationary tap is a dot
        guard points.count > 500 else { return points }
        // Exactly 500 samples including both endpoints (never a 501st point).
        return (0..<500).map { points[$0 * (points.count - 1) / 499] }
    }
    private enum BoardError: LocalizedError {
        case invalidAck, incomplete, upgrade
        var errorDescription: String? {
            switch self {
            case .upgrade: return "Server upgrade required for safe drawing sync."
            case .invalidAck: return "Invalid drawing acknowledgement."
            case .incomplete: return "Board exceeds snapshot limit; no partial board was adopted."
            }
        }
    }
}
