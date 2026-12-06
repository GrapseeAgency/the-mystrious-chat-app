import Foundation
import CryptoKit

/// Section 8 items 6/7/8/10 - durable offline intent journal (iOS mirror of
/// the Android Section8IntentJournal). An intent is persisted BEFORE the
/// network call and removed ONLY after a confirmed server receipt, so a
/// process loss replays the SAME clientId + original client clock and the
/// server's total order converges instead of duplicating.
@MainActor
final class PulseSection8Journal {
    static let shared = PulseSection8Journal()
    struct Intent: Codable, Sendable {
        let kind: String      // "block" | "unblock" | "report" | "folder-create" | "phrase-create" | "phrase-delete" | "profile-patch" (Section 13)
        let clientId: String
        let intentAtMs: Int64
        let targetId: String
        let payload: [String: String]
    }

    private let defaults: UserDefaults
    init(defaults: UserDefaults = .standard) { self.defaults = defaults }

    /// Section 14 item 9 - write faults are observable. A failed journal
    /// write keeps every PREVIOUS row (nothing is traded away); the flag
    /// lets surfaces report "not saved yet, will retry" honestly instead of
    /// assuming durability.
    private(set) var lastWriteFailed = false

    private func key(_ owner: String) -> String { "pulse.section8.pending.v1." + owner }

    /// Tolerant read: an unreadable payload reads as empty AND IS RETAINED
    /// (a read never deletes - recovery stays possible).
    private func read(_ owner: String) -> [Intent] {
        guard let data = defaults.data(forKey: key(owner)) else { return [] }
        return (try? JSONDecoder().decode([Intent].self, from: data)) ?? []
    }

    @discardableResult
    private func write(_ owner: String, _ intents: [Intent]) -> Bool {
        guard let data = try? JSONEncoder().encode(intents) else {
            lastWriteFailed = true
            return false
        }
        defaults.set(data, forKey: key(owner))
        lastWriteFailed = false
        return true
    }

    func enqueue(owner: String, kind: String, targetId: String, payload: [String: String] = [:]) -> Intent {
        let intent = Intent(
            kind: kind,
            clientId: UUID().uuidString.replacingOccurrences(of: "-", with: ""),
            intentAtMs: Int64(Date().timeIntervalSince1970 * 1000),
            targetId: targetId,
            payload: payload)
        var intents = read(owner)
        intents.append(intent)
        write(owner, intents)
        return intent
    }

    /// Retry only from a new explicit action, and never replay another gateway's intent.
    func enqueueOrReusePairBlock(owner: String, gateway: String, target: String) -> Intent? {
        guard !owner.isEmpty, !gateway.isEmpty, !target.isEmpty else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        let payload = ["_gateway": gateway]
        if let prior = read(owner).last(where: { $0.kind == "block" && $0.targetId == target && $0.payload == payload }) {
            return prior
        }
        let intent = enqueue(owner: owner, kind: "block", targetId: target, payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == intent.clientId }) ? intent : nil
    }

    func retirePairBlockAfterReviewedUnblock(owner: String, gateway: String, target: String) {
        let intents = read(owner)
        let retained = intents.filter {
            !($0.kind == "block" && $0.targetId == target && $0.payload["_gateway"] == gateway)
        }
        if retained.count != intents.count { write(owner, retained) }
    }

    func pendingAccountReports(owner: String, gateway: String, target: String) -> [Intent] {
        read(owner).filter { $0.kind == "report" && $0.targetId == target &&
            $0.payload["_gateway"] == gateway && $0.payload["evidenceBinding"] != nil }
    }

    func enqueueOrReuseAccountReport(owner: String, gateway: String, target: String, reason: String, details: String) -> Intent? {
        guard !owner.isEmpty, !gateway.isEmpty, !target.isEmpty else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        func bind(_ id: String) -> String {
            SHA256.hash(data: Data((id + ":" + details).utf8)).map { String(format: "%02x", $0) }.joined()
        }
        if let prior = pendingAccountReports(owner: owner, gateway: gateway, target: target).last(where: {
            $0.payload["reason"] == reason && $0.payload["evidenceBinding"] == bind($0.clientId)
        }) { return prior }

        let id = UUID().uuidString.replacingOccurrences(of: "-", with: "")
        let intent = Intent(kind: "report", clientId: id, intentAtMs: Int64(Date().timeIntervalSince1970 * 1000),
                            targetId: target, payload: ["_gateway": gateway, "reason": reason, "evidenceBinding": bind(id)])
        // No report evidence is stored in defaults or replayed automatically.
        guard write(owner, read(owner) + [intent]), read(owner).contains(where: { $0.clientId == id }) else { return nil }
        return intent
    }

    /// A delayed or malformed receipt must leave the original publication
    /// recoverable. Reuse a matching pending body, scoped to its gateway.
    func enqueueOrReuseStory(owner: String, gateway: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, !gateway.isEmpty else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil {
            lastWriteFailed = true
            return nil
        }
        var scoped = payload
        scoped["_gateway"] = gateway
        let candidates = read(owner).filter { $0.kind == "story-publish" }
        if let previous = candidates.first(where: { $0.payload == scoped }) { return previous }
        let content = scoped.filter { $0.key != "audienceMode" && $0.key != "audienceRevision" }
        guard !candidates.contains(where: { pending in
            pending.payload.filter { $0.key != "audienceMode" && $0.key != "audienceRevision" } == content
        }) else { return nil }
        let written = enqueue(owner: owner, kind: "story-publish", targetId: "", payload: scoped)
        guard !lastWriteFailed, read(owner).contains(where: { $0.clientId == written.clientId }) else { return nil }
        return written
    }

    func enqueueOrReuseEvent(owner: String, room: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, !room.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let pending = read(owner).first(where: { $0.kind == "event-create" && $0.targetId == room && $0.payload == payload }) {
            return pending
        }
        let pending = enqueue(owner: owner, kind: "event-create", targetId: room, payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == pending.clientId }) ? pending : nil
    }

    func enqueueOrReuseKanban(owner: String, room: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, !room.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let pending = read(owner).first(where: { $0.kind == "kanban-create" && $0.targetId == room && $0.payload == payload }) {
            return pending
        }
        let pending = enqueue(owner: owner, kind: "kanban-create", targetId: room, payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == pending.clientId }) ? pending : nil
    }

    func enqueueOrReusePersonalTask(owner: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let pending = read(owner).first(where: { $0.kind == "task-create" && $0.targetId.isEmpty && $0.payload == payload }) {
            return pending
        }
        let pending = enqueue(owner: owner, kind: "task-create", targetId: "", payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == pending.clientId }) ? pending : nil
    }

    func enqueueOrReuseFolder(owner: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let pending = read(owner).first(where: { $0.kind == "folder-create" && $0.targetId.isEmpty && $0.payload == payload }) {
            return pending
        }
        let pending = enqueue(owner: owner, kind: "folder-create", targetId: "", payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == pending.clientId }) ? pending : nil
    }

    func enqueueOrReuseReminder(owner: String, room: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, !room.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let pending = read(owner).first(where: { $0.kind == "reminder-create" && $0.targetId == room && $0.payload == payload }) {
            return pending
        }
        let pending = enqueue(owner: owner, kind: "reminder-create", targetId: room, payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == pending.clientId }) ? pending : nil
    }

    func enqueueOrReusePhrase(owner: String, kind: String, target: String, payload: [String: String]) -> Intent? {
        guard !owner.isEmpty, payload["_gateway"]?.isEmpty == false else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        if let match = read(owner).first(where: { $0.kind == kind && $0.targetId == target && $0.payload == payload }) {
            return match
        }
        let intent = enqueue(owner: owner, kind: kind, targetId: target, payload: payload)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == intent.clientId }) ? intent : nil
    }

    /// Confirmed receipts are the ONLY way a row leaves the journal.
    func confirm(owner: String, clientId: String) {
        write(owner, read(owner).filter { $0.clientId != clientId })
    }

    func pending(owner: String) -> [Intent] { read(owner) }

    /// The exact intent body the API calls replay with.
    func blockBody(_ intent: Intent) -> [String: Any] {
        var body: [String: Any] = [
            "clientId": intent.clientId,
            "intentAt": ISO8601DateFormatter().string(from: Date(timeIntervalSince1970: Double(intent.intentAtMs) / 1000)),
        ]
        if !intent.targetId.isEmpty { body["userId"] = intent.targetId }
        return body
    }

    /// Never assign an older, unscoped write to whichever server is active.
    func enqueueReviewedProfile(owner: String, gateway: String, revision: Int64?, fields: [String: String]) -> Intent? {
        guard !owner.isEmpty, !gateway.isEmpty, !fields.isEmpty else { return nil }
        if let data = defaults.data(forKey: key(owner)),
           (try? JSONDecoder().decode([Intent].self, from: data)) == nil { return nil }
        var body = fields
        body["_gateway"] = gateway
        if let revision { body["_revision"] = String(revision) }
        if let previous = read(owner).last(where: { $0.kind == "profile-patch" && $0.targetId == owner && $0.payload == body }) {
            return previous
        }
        let intent = enqueue(owner: owner, kind: "profile-patch", targetId: owner, payload: body)
        return !lastWriteFailed && read(owner).contains(where: { $0.clientId == intent.clientId }) ? intent : nil
    }

    // MARK: Section 13 item 9 - profile patches

    /// PATCH /api/users/{id} replay body: the ORIGINAL profile field
    /// instructions + the SAME durable clientId (a replayed write returns the
    /// stored result with `replayed: true`; a different instruction set under
    /// the same identity is refused 409 profile_operation_mismatch).
    func profilePatchBody(_ intent: Intent) -> [String: Any] {
        var body: [String: Any] = [:]
        for (key, value) in intent.payload where PulseAPIClient.profilePatchFields.contains(key) {
            body[key] = value
        }
        body["clientId"] = intent.clientId
        return body
    }
}
