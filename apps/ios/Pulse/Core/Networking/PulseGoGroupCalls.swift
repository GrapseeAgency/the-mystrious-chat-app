import Foundation

struct GoGroupState: Decodable, Equatable {
    let conversationId: String
    let callId: String
    let kind: String
    let hostId: String?
    let startedAt: Int64?
    let members: [PulseGroupCallMember]

    func confirmed(room: String) -> Bool {
        conversationId == room && ["voice", "video"].contains(kind) &&
        members.count <= 8 && Set(members.map(\.id)).count == members.count &&
        members.allSatisfy { !$0.id.isEmpty && Self.identity($0.participantVersion ?? "") } &&
        (members.isEmpty ? callId.isEmpty :
            Self.identity(callId) && (startedAt ?? -1) >= 0 && members.first?.id == hostId)
    }

    static func identity(_ value: String) -> Bool {
        (16...128).contains(value.utf8.count) && value.utf8.allSatisfy {
            (65...90).contains($0) || (97...122).contains($0) || (48...57).contains($0) || $0 == 45 || $0 == 95
        }
    }

    var raw: [String: Any] {
        var result: [String: Any] = ["conversationId": conversationId, "callId": callId,
            "kind": kind, "members": members.map { $0.goSignalRaw }]
        result["hostId"] = hostId
        result["startedAt"] = startedAt
        return result
    }

    var snapshot: PulseGroupCallStateSnapshot {
        .init(callId: callId.isEmpty ? nil : callId, kind: kind, startedAtMs: startedAt, members: members)
    }
}

struct GoGroupStateReceipt: Decodable {
    let ownerId: String, version: Int
    let state: GoGroupState
}

struct GoGroupSignalReceipt: Decodable {
    let ownerId: String, version: Int, conversationId: String, callId: String
    let joinAttemptId: String, event: String?, accepted: Bool
    let state: GoGroupState?
}

struct GoGroupPeerSignal: Decodable {
    let conversationId: String, callId: String, kind: String, from: String, to: String
    let senderVersion: String, recipientVersion: String
    let sdp: String?, candidate: String?, sdpMid: String?, sdpMLineIndex: Int32?

    var raw: [String: Any] {
        var result: [String: Any] = ["conversationId": conversationId, "callId": callId,
            "kind": kind, "from": from, "to": to]
        result["sdp"] = sdp
        result["candidate"] = candidate
        result["sdpMid"] = sdpMid
        result["sdpMLineIndex"] = sdpMLineIndex.map { Int($0) }
        return result
    }
}

struct GoGroupFeed: Decodable {
    struct Signal: Decodable {
        let seq: Int64, event: String, payload: GoGroupPeerSignal
    }
    let ownerId: String, version: Int, joinAttemptId: String
    let state: GoGroupState
    let signals: [Signal]
    let nextCursor: Int64
    let hasMore: Bool
    let requestedAfter: Int64?
}

struct GoGroupAdmissionRetirement: Decodable, Equatable, Sendable {
    let version: Int
    let ownerId: String, conversationId: String, callId: String, joinAttemptId: String, reason: String
    let requestedAfter: Int64

    func confirms(owner: String, room: String, call: String, attempt: String, after: Int64) -> Bool {
        version == 1 && ownerId == owner && conversationId == room && callId == call &&
            joinAttemptId == attempt && requestedAfter == after && ["call_ended", "admission_ended"].contains(reason)
    }
}

struct GoGroupRing: Decodable {
    let conversationId: String, callId: String, kind: String, title: String, expiresAt: String
    let caller: PulseGroupCallMember

    var raw: [String: Any] {
        ["conversationId": conversationId, "callId": callId, "kind": kind,
         "title": title, "expiresAt": expiresAt, "caller": caller.goSignalRaw]
    }
}

struct GoGroupRings: Decodable {
    let ownerId: String, version: Int
    let rings: [GoGroupRing]
    let complete: Bool?
    var confirmsAbsence: Bool { complete ?? (rings.count < 20) }
}

/// Account-owned bridge. No roster or ring can become live without a confirmed
/// backend receipt. Every outbound signal captures the peer admission version.
@MainActor
final class PulseGoGroupCalls {
    private struct Admission {
        let room: String, attempt: String, kind: String
        let expected: String?
        var state: GoGroupState?
        var cursor: Int64 = 0
        var confirmedAt: TimeInterval = 0
    }
    private let client: PulseAPIClient
    private let current: () -> Bool
    private let available: () -> Bool
    private let emit: (String, [String: Any]) -> Void
    private let disconnected: () -> Void
    private let credentialRetired: (Error) async -> Bool
    private var admission: Admission?
    private var loop: Task<Void, Never>?
    private var tail: Task<Void, Never>?
    private var serial = UUID()
    private var pending = 0
    private var rings: [String: GoGroupRing] = [:]
    private var surfaced: [String: Date] = [:]
    private(set) var ready = false

    init(client: PulseAPIClient, current: @escaping () -> Bool, available: @escaping () -> Bool,
         emit: @escaping (String, [String: Any]) -> Void, disconnected: @escaping () -> Void,
         credentialRetired: @escaping (Error) async -> Bool) {
        self.client = client
        self.current = current
        self.available = available
        self.emit = emit
        self.disconnected = disconnected
        self.credentialRetired = credentialRetired
    }

    var isReady: Bool { ready && current() && available() }

    func start() {
        guard loop == nil else { return }
        loop = Task { [weak self] in await self?.poll() }
    }

    func stop() {
        loop?.cancel()
        loop = nil
        reset()
        surfaced.removeAll()
    }

    private func reset() {
        let shouldDisconnect = ready || admission != nil
        ready = false
        admission = nil
        serial = UUID()
        tail?.cancel()
        tail = nil
        pending = 0
        for ring in rings.values {
            emit("gcall:ended", ["conversationId": ring.conversationId, "callId": ring.callId])
        }
        rings.removeAll()
        if shouldDisconnect { disconnected() }
    }

    func state(in room: String) async throws -> PulseGroupCallStateSnapshot {
        let state = try await client.goGroupState(room: room)
        guard current(), !Task.isCancelled else { throw CancellationError() }
        return state.snapshot
    }

    func ring(room: String, id: String) async throws {
        guard isReady, let a = admission, a.room == room, a.state?.callId == id else {
            throw CancellationError()
        }
        try await client.goGroupRing(room: room, call: id, attempt: a.attempt)
    }

    func send(event: String, raw: [String: Any]) -> Bool {
        guard isReady, let room = raw["conversationId"] as? String, room.hasPrefix("g_") else { return false }
        guard pending < 256 || event == "gcall:leave" else { return false }
        var body: [String: Any] = ["event": event]
        let attempt: String
        let sentCall: String
        switch event {
        case "gcall:join":
            guard admission == nil, let user = raw["user"] as? [String: Any],
                  user["id"] as? String == client.userId,
                  let id = raw["joinAttemptId"] as? String, GoGroupState.identity(id),
                  let kind = raw["kind"] as? String, ["voice", "video"].contains(kind) else { return false }
            let expected = raw["expectedCallId"] as? String
            if let expected, !GoGroupState.identity(expected) { return false }
            attempt = id
            sentCall = ""
            body["expectedCallId"] = expected
            body["kind"] = kind
            admission = Admission(room: room, attempt: id, kind: kind, expected: expected)
        case "gcall:leave":
            guard let a = admission, a.room == room, raw["from"] as? String == client.userId,
                  raw["joinAttemptId"] as? String == a.attempt else { return false }
            attempt = a.attempt
            sentCall = a.state?.callId ?? ""
            body["kind"] = a.kind
            if !sentCall.isEmpty { body["callId"] = sentCall }
            admission = nil
        case "gcall:offer", "gcall:answer", "gcall:ice":
            guard let a = admission, a.room == room, let state = a.state,
                  raw["callId"] as? String == state.callId, raw["from"] as? String == client.userId,
                  let target = raw["to"] as? String, target != client.userId,
                  let version = state.members.first(where: { $0.id == target })?.participantVersion else { return false }
            attempt = a.attempt
            sentCall = state.callId
            body["kind"] = a.kind
            body["callId"] = sentCall
            body["to"] = target
            body["recipientVersion"] = version
            for key in ["sdp", "candidate", "sdpMid", "sdpMLineIndex"] { body[key] = raw[key] }
        default:
            return false
        }
        body["joinAttemptId"] = attempt
        let prior = tail, batch = serial
        pending += 1
        tail = Task { [weak self] in
            await prior?.value
            guard let self, self.serial == batch, self.current(), !Task.isCancelled else { return }
            defer { if self.serial == batch { self.pending -= 1 } }
            if event != "gcall:join" && event != "gcall:leave" && self.admission?.attempt != attempt { return }
            do {
                let receipt = try await self.client.goGroupSend(room: room, event: event, call: sentCall, attempt: attempt, body: body)
                guard self.serial == batch, self.current(), self.admission?.attempt == attempt, !Task.isCancelled else { return }
                if event == "gcall:join", let state = receipt.state, let a = self.admission {
                    guard (a.expected == nil || a.expected == state.callId), state.kind == a.kind,
                          state.members.contains(where: { $0.id == self.client.userId && $0.participantVersion == attempt }) else {
                        self.reset()
                        return
                    }
                    self.admission?.state = state
                    self.admission?.confirmedAt = ProcessInfo.processInfo.systemUptime
                    self.emit("gcall:state", state.raw)
                }
            } catch {
                guard self.serial == batch, self.current(), self.admission?.attempt == attempt else { return }
                if await self.credentialRetired(error) { return }
                guard !Task.isCancelled, self.serial == batch, self.current(),
                      self.admission?.attempt == attempt else { return }
                // A peer can leave during negotiation. Wait for the roster
                // feed to remove them rather than disconnecting everyone.
                if event != "gcall:join", let error = error as? PulseAPIClient.Failure, error.status == 410 { return }
                self.reset()
            }
        }
        return true
    }

    private func poll() async {
        var failures = 0
        var nextRingRead: TimeInterval = 0
        var ringRead: Task<Void, Never>?
        var lastRingProof: TimeInterval?
        var ringFailures = 0
        defer { ringRead?.cancel() }
        while current(), !Task.isCancelled {
            guard available() else {
                ringRead?.cancel()
                reset()
                lastRingProof = nil
                ringFailures = 0
                nextRingRead = 0
                try? await Task.sleep(nanoseconds: 1_000_000_000)
                continue
            }
            do {
                let now = ProcessInfo.processInfo.systemUptime
                if ringRead == nil, now >= nextRingRead {
                    ringRead = Task { @MainActor in
                        defer { ringRead = nil }
                        do {
                            let page = try await client.goGroupRings()
                            guard current(), available(), !Task.isCancelled else { return }
                            let confirmedAt = ProcessInfo.processInfo.systemUptime
                            lastRingProof = confirmedAt
                            nextRingRead = confirmedAt + 2
                            ringFailures = 0
                            ready = true
                            updateRings(page.rings, confirmsAbsence: page.confirmsAbsence)
                        } catch {
                            guard current(), available(), !Task.isCancelled else { return }
                            if await credentialRetired(error) { return }
                            guard current(), available(), !Task.isCancelled else { return }
                            ringFailures = min(4, ringFailures + 1)
                            let retry = (error as? PulseAPIClient.Failure)?.retryAfter ?? 0
                            nextRingRead = ProcessInfo.processInfo.systemUptime + Double(max(1 << ringFailures, retry))
                        }
                    }
                }
                updateRings([], confirmsAbsence: false)
                if admission == nil, ready, now - (lastRingProof ?? 0) >= 8 { reset() }
                var backlog = false
                if let a = admission, let prior = a.state {
                    let page: GoGroupFeed
                    do {
                        page = try await client.goGroupFeed(room: a.room, call: prior.callId, attempt: a.attempt, after: a.cursor)
                    } catch let failure as PulseAPIClient.Failure {
                        guard current(), available(), !Task.isCancelled else { continue }
                        guard let ended = failure.groupCallRetirement, failure.status == 410,
                              ended.confirms(owner: client.userId, room: a.room, call: prior.callId,
                                             attempt: a.attempt, after: a.cursor) else { throw failure }
                        if admission?.attempt == a.attempt {
                            admission = nil
                            emit("gcall:admission-ended", ["conversationId": a.room, "callId": prior.callId,
                                 "joinAttemptId": a.attempt, "reason": ended.reason])
                        }
                        continue
                    }
                    guard current(), available(), !Task.isCancelled else { continue }
                    if admission?.attempt == a.attempt {
                        ready = true
                        admission?.state = page.state
                        admission?.cursor = page.nextCursor
                        admission?.confirmedAt = ProcessInfo.processInfo.systemUptime
                        if page.state != prior { emit("gcall:state", page.state.raw) }
                        for signal in page.signals where admission?.attempt == a.attempt {
                            emit(signal.event, signal.payload.raw)
                        }
                        backlog = page.hasMore
                    }
                }
                failures = 0
                try await Task.sleep(nanoseconds: backlog ? 70_000_000 : (admission == nil ? 1_000_000_000 : 650_000_000))
            } catch {
                guard current(), !Task.isCancelled else { return }
                if await credentialRetired(error) { return }
                guard current(), !Task.isCancelled else { return }
                let failure = error as? PulseAPIClient.Failure
                let retry = failure?.retryAfter ?? 0
                let held = admission.map {
                    $0.confirmedAt > 0 && ProcessInfo.processInfo.systemUptime - $0.confirmedAt + TimeInterval(max(2, retry)) <= 12
                } == true
                if !held { reset() }
                failures = min(failures + 1, 4)
                let delay = held ? min(1 << failures, 2) : (1 << failures)
                let seconds = max(delay, retry)
                try? await Task.sleep(nanoseconds: UInt64(seconds) * 1_000_000_000)
            }
        }
    }

    private func updateRings(_ items: [GoGroupRing], confirmsAbsence: Bool) {
        let now = Date()
        surfaced = surfaced.filter { $0.value > now }
        func live(_ ring: GoGroupRing) -> Bool { (PulseFormat.date(ring.expiresAt) ?? .distantPast) > now }
        let fresh = Dictionary(uniqueKeysWithValues: items.filter(live).map { ($0.callId, $0) })
        let next = confirmsAbsence ? fresh : rings.filter { live($0.value) }.merging(fresh) { _, new in new }
        for (call, ring) in rings where next[call] == nil &&
            admission?.state?.callId != call && admission?.expected != call {
            emit("gcall:ended", ["conversationId": ring.conversationId, "callId": call])
        }
        rings = next
        for ring in items where fresh[ring.callId] != nil && surfaced[ring.callId] == nil {
            guard let expires = PulseFormat.date(ring.expiresAt), expires > now else { continue }
            surfaced[ring.callId] = expires
            emit("gcall:ring", ring.raw)
        }
    }
}
