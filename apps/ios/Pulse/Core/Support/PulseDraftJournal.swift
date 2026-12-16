import Foundation

struct PulseDraftReceipt {
    fileprivate let owner: UUID
    fileprivate let draft: PulseDraftConsumption

    // Reset an in-progress local preview even if a later edit restores the same text.
    // This is a view identity only. A send still requires matches(_:) and the outbox fence.
    struct PreviewID: Hashable {
        fileprivate let owner: UUID
        fileprivate let revision: UInt64
    }
    var previewID: PreviewID { PreviewID(owner: owner, revision: draft.revision) }
}

/// The main-actor front buffer makes a rapid reopen see the last keystroke even
/// before SQLite commits. The writer does finite storage work off the UI actor.
@MainActor
final class PulseDraftJournal {
    private struct Snapshot {
        let owner: UInt64
        let revision: UInt64
        let text: String?
        let storageRevision: UInt64
    }
    private static var snapshots: [String: Snapshot] = [:]

    enum Failure: LocalizedError {
        case displaced
        var errorDescription: String? { "Another window owns this draft. Your text is saved separately in Composer recovery; copy it before replacing the other draft." }
    }
    static func hasPending(store: PulseStore, conversationId: String, parentId: String? = nil) -> Bool {
        let key = store.storageIdentity + "\u{0}" + PulseThreadDraft.key(conversationId, parentId: parentId)
        guard let value = snapshots[key], value.text != nil else { return false }
        return value.storageRevision == store.captureDraftConsumption(conversationId: conversationId, parentId: parentId).revision
    }
    private actor Writer {
        private var detachedRevisions: [String: UInt64] = [:]
        func preserve(_ text: String, id: UUID, revision: UInt64, store: PulseStore, room: String, root: String?) throws {
            let key = store.storageIdentity + id.uuidString
            guard revision >= (detachedRevisions[key] ?? 0) else { return }
            try store.preserveDetachedDraft(text: text, id: id, room: room, root: root)
            detachedRevisions[key] = revision
        }
        var newest: [String: (owner: UInt64, revision: UInt64)] = [:]

        func save(_ text: String, revision: UInt64, owner: UInt64, store: PulseStore, room: String, writeRevision: UInt64) throws {
            let key = store.storageIdentity + "\u{0}" + room
            if let previous = newest[key] {
                guard owner > previous.owner || (owner == previous.owner && revision >= previous.revision) else { return }
            }
            newest[key] = (owner, revision)
            try store.saveDraftSnapshot(conversationId: room, text: text, expectedRevision: writeRevision)
        }
    }
    /// A schedule identity cannot retire before its local clear/newer draft is
    /// durable. The finite writer may otherwise still be queued when the UI ACKs.
    static func flushPending(store: PulseStore, conversationId: String) async throws {
        let key = store.storageIdentity + "\u{0}" + conversationId
        guard let pending = snapshots[key], let text = pending.text else { return }
        try await writer.save(text,revision: pending.revision,owner: pending.owner,store: store,
            room: conversationId,writeRevision: pending.storageRevision)
        guard store.captureDraftConsumption(conversationId: conversationId).revision == pending.storageRevision else {
            throw CocoaError(.userCancelled)
        }
        if let current = snapshots[key], current.owner == pending.owner, current.revision == pending.revision {
            snapshots[key] = Snapshot(owner: pending.owner,revision: pending.revision,text: nil,storageRevision: pending.storageRevision)
        }
    }
    private static let writer = Writer()
    private let store: PulseStore
    private let room: String
    private let conversationId: String
    private let parentId: String?
    private let key: String
    private let owner = DispatchTime.now().uptimeNanoseconds
    private let receiptOwner = UUID()

    init(store: PulseStore, conversationId: String, parentId: String? = nil) {
        self.store = store
        self.conversationId = conversationId
        self.parentId = parentId
        let storageRoom = PulseThreadDraft.key(conversationId, parentId: parentId)
        self.room = storageRoom
        self.key = store.storageIdentity + "\u{0}" + storageRoom
        // Claim ownership synchronously; even a not-yet-started old disposal
        // task cannot overwrite a new room's composer after this point.
        let current = store.captureDraftConsumption(conversationId: conversationId, parentId: parentId).revision
        let pending = Self.snapshots[key].flatMap { $0.storageRevision == current ? $0.text : nil }
        Self.snapshots[key] = Snapshot(owner: owner, revision: 0, text: pending, storageRevision: current)
    }

    var isCurrentOwner: Bool { Self.snapshots[key]?.owner == owner }

    var snapshot: String? {
        let current = store.captureDraftConsumption(conversationId: conversationId, parentId: parentId).revision
        if let snapshot = Self.snapshots[key], snapshot.storageRevision == current, let text = snapshot.text { return text }
        return store.draftSnapshot(conversationId: room)
    }

    /// Call synchronously on each UI change, before creating any observer task.
    func submit(_ text: String, revision: UInt64) -> Task<Void, Error> {
        if let previous = Self.snapshots[key], previous.owner > owner {
            let store = store, room = conversationId, root = parentId, id = receiptOwner
            return Task<Void, Error> {
                try await Self.writer.preserve(text, id: id, revision: revision, store: store, room: room, root: root)
                throw Failure.displaced
            }
        }
        if let previous = Self.snapshots[key], previous.owner == owner && previous.revision > revision {
            return Task<Void, Error> { }
        }
        let value = text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "" : text
        let store = store, room = room, owner = owner, key = key
        let writeRevision = store.reserveDraftWrite(conversationId: room)
        Self.snapshots[key] = Snapshot(owner: owner, revision: revision, text: value, storageRevision: writeRevision)
        return Task {
            try await Self.writer.save(value, revision: revision, owner: owner, store: store, room: room, writeRevision: writeRevision)
            if let current = Self.snapshots[key], current.owner == owner, current.revision == revision {
                // The committed value can now be read from SQLite. Keep the
                // ordering fence, but do not retain every draft's body in RAM.
                Self.snapshots[key] = Snapshot(owner: owner, revision: revision, text: nil, storageRevision: writeRevision)
            }
        }
    }

    func prepareSend(reviewedTreatmentID: UUID? = nil, matching receipt: PulseDraftReceipt? = nil) throws -> PulseDraftConsumption {
        guard isCurrentOwner, reviewedTreatmentID == nil || parentId == nil else { throw CocoaError(.userCancelled) }
        if let receipt, !matches(receipt) {
            throw PulseAPIClient.Failure(kind: .validation,
                message: "The reply draft changed. Review it again. Nothing was queued.")
        }
        // Reuse the reviewed token, not a newer revision captured after the
        // comparison. The storage transaction can still refuse that old token.
        var token = receipt?.draft ?? store.captureDraftConsumption(conversationId: conversationId, parentId: parentId)
        token.reviewedTreatmentID = reviewedTreatmentID
        return token
    }

    /// HTTP acknowledgements may clear only the exact draft snapshot submitted.
    /// Checking text equality would erase an edit-away/edit-back draft or another window's write.
    func captureReceipt() -> PulseDraftReceipt? {
        guard isCurrentOwner else { return nil }
        return PulseDraftReceipt(owner: receiptOwner,
            draft: store.captureDraftConsumption(conversationId: conversationId, parentId: parentId))
    }

    func matches(_ receipt: PulseDraftReceipt) -> Bool {
        let draft = receipt.draft
        guard isCurrentOwner, receipt.owner == receiptOwner, draft.storageIdentity == store.storageIdentity,
              draft.conversationId == conversationId, draft.parentId == parentId else { return false }
        return draft.revision == store.captureDraftConsumption(conversationId: conversationId, parentId: parentId).revision
    }

    /// Called synchronously after the same transaction committed queue + clear.
    func didConsumeDraft() {
        guard let current = Self.snapshots[key], current.owner == owner else { return }
        Self.snapshots[key] = Snapshot(owner: owner, revision: current.revision &+ 1, text: nil,
            storageRevision: store.captureDraftConsumption(conversationId: conversationId, parentId: parentId).revision)
    }

    func save(_ text: String, revision: UInt64) async throws {
        try await submit(text, revision: revision).value
    }
}
