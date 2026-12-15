import Foundation

/// Process-local ordering only. The actual draft/operation handoff is a SQLite
/// transaction; old tasks do not survive a process restart. Store handles for the
/// same database share this fence so a reopened view cannot revive older text.
final class PulseDraftWriteFence: @unchecked Sendable {
    private final class Registry: @unchecked Sendable {
        let lock = NSLock()
        var stores: [String: PulseDraftWriteFence] = [:]
    }
    private static let registry = Registry()
    static func shared(for identity: String) -> PulseDraftWriteFence {
        registry.lock.lock(); defer { registry.lock.unlock() }
        if let existing = registry.stores[identity] { return existing }
        let fence = PulseDraftWriteFence()
        registry.stores[identity] = fence
        return fence
    }

    private let editLock = NSLock()
    private var failedEdits: [String: PulseComposerLocalEdit] = [:]
    /// Shared across reopened handles. Acquire before SQLite, never from inside
    /// a database transaction, so edit recovery cannot invert the lock order.
    func withEditSnapshot<T>(_ key: String, action: (inout PulseComposerLocalEdit?) throws -> T) rethrows -> T {
        editLock.lock()
        var value = failedEdits[key]
        defer { failedEdits[key] = value; editLock.unlock() }
        return try action(&value)
    }
    private let lock = NSLock()
    private var revisions: [String: UInt64] = [:]
    private var settled: [String: UInt64] = [:]

    func reserve(_ room: String) -> UInt64 {
        lock.lock(); defer { lock.unlock() }
        revisions[room, default: 0] &+= 1
        return revisions[room, default: 0]
    }

    func current(_ room: String) -> UInt64 {
        lock.lock(); defer { lock.unlock() }
        return revisions[room, default: 0]
    }

    @discardableResult
    func write(_ room: String, expected: UInt64?, action: () throws -> Void) throws -> Bool {
        lock.lock(); defer { lock.unlock() }
        if let expected, expected != revisions[room, default: 0] { return false }
        try action()
        if expected == nil { revisions[room, default: 0] &+= 1 }
        settled[room] = revisions[room, default: 0]
        return true
    }

    /// A manager may delete only the displayed, fully persisted revision.
    /// A reserved journal write is newer intent even before SQLite contains it.
    func removeIfCurrent(_ room: String, expected: UInt64, action: () throws -> Bool) throws -> Bool {
        lock.lock(); defer { lock.unlock() }
        guard revisions[room, default: 0] == expected, settled[room, default: 0] == expected else { return false }
        guard try action() else { return false }
        revisions[room, default: 0] &+= 1
        settled[room] = revisions[room, default: 0]
        return true
    }

    /// Always persist the operation, but only consume the draft revision it owns.
    func enqueue(_ room: String, expected: UInt64, action: (Bool) throws -> Void) throws -> Bool {
        lock.lock(); defer { lock.unlock() }
        let consume = expected == revisions[room, default: 0]
        try action(consume)
        if consume {
            revisions[room, default: 0] &+= 1
            settled[room] = revisions[room, default: 0]
        }
        return consume
    }
}

struct PulseDraftConsumption {
    let storageIdentity: String
    let conversationId: String
    let revision: UInt64
    var parentId: String? = nil
    var reviewedTreatmentID: UUID? = nil
    var storageKey: String { PulseThreadDraft.key(conversationId, parentId: parentId) }
}


/// A local review token, never a message body and never a wire payload.
struct PulseComposerTreatment: Codable, Equatable {
    let effect: String
    let id: UUID
    var valid: Bool { ["explosive", "magic", "soundword", "whisperline"].contains(effect) }
}

/// Separate local namespace in the existing draft table. Lengths avoid delimiter collisions.
enum PulseThreadDraft {
    static func key(_ room: String, parentId: String?) -> String {
        guard let parentId else { return room }
        return "thread-draft:v1|\(room.utf16.count):\(room)|\(parentId.utf16.count):\(parentId)"
    }
    static func scope(_ key: String) throws -> (room: String, root: String?) {
        guard isThread(key) else { return (key,nil) }
        let units = Array(key.utf16)
        var offset = "thread-draft:v1|".utf16.count
        func field() throws -> String {
            guard let colon = units[offset...].firstIndex(of: 58),
                  let size = Int(String(decoding: units[offset..<colon], as: UTF16.self)),
                  (1...128).contains(size), colon + 1 + size <= units.count else { throw CocoaError(.coderInvalidValue) }
            offset = colon + 1 + size
            return String(decoding: units[(colon + 1)..<offset], as: UTF16.self)
        }
        let room = try field()
        guard offset < units.count, units[offset] == 124 else { throw CocoaError(.coderInvalidValue) }
        offset += 1
        let root = try field()
        guard offset == units.count, Self.key(room,parentId: root).utf16.elementsEqual(key.utf16) else { throw CocoaError(.coderInvalidValue) }
        return (room,root)
    }
    static func isThread(_ key: String) -> Bool { key.hasPrefix("thread-draft:v1|") }
}
