import Foundation
import SocketIO

/// REAL Socket.IO relay client - mirrors Android PulseSocketClient and the
/// web use-pulse-socket.ts: connect → emit join → typed signal stream.
///
/// Wave 0 power-up: subscribes the FULL S→C event set from
/// packages/protocol/src/contracts.ts (SERVER_EVENTS), re-emits `join` on
/// every (re)connect (socket.io always fires a fresh `.connect` after a
/// successful reconnect), and surfaces the connection state as a signal.
@MainActor
public final class PulseSocketClient {
    public enum Signal {
        case connectionState(connected: Bool)
        case joined(onlineUserIds: [String])
        case presenceSnapshot(onlineUserIds: [String])
        case messageNew(conversationId: String, raw: [String: Any])
        /// N3-b - payload is { type, message (tombstoned), recipientIds, conversationId }.
        case messageDeleted(conversationId: String, raw: [String: Any])
        /// N3-b - payload is { type, message (fresh reactions), ... }.
        case messageReact(conversationId: String, raw: [String: Any])
        case messageRead(conversationId: String, userId: String, lastReadAt: String?,
                         messageIds: [String] = [], readerMembershipId: String? = nil, all: Bool = false)
        /// Wave 0 - the rest of the message:* relay family (edited / pinned /
        /// viewed / poll:voted / link:preview / translation:added). The payload
        /// is the same SocketMessageEvent envelope; features decode it later.
        case messageEnvelope(event: String, conversationId: String, raw: [String: Any])
        /// Wave 0 - { conversationId, conversation?: WireConversationSummary }.
        case privateFeedsChanged(userId: String)
        /// Section 13 item 7 - the relay's NEW `settings:changed` event
        /// (payload { userId, revision }) fires on EVERY accepted settings
        /// patch; the session re-pulls GET /api/settings for its own id.
        case settingsChanged(userId: String, revision: Int64?)
        case savedChanged(userId: String, messageId: String)
        case conversationUpdated(conversationId: String, raw: [String: Any])
        case typing(conversationId: String, userId: String, userName: String, isTyping: Bool)
        // Voice rooms (R21-b).
        case voiceRoster(conversationId: String, roster: [[String: Any]])
        case voicePtt(conversationId: String, userId: String, active: Bool)
        case voiceChunk(conversationId: String, userId: String, seq: Int, data: String)
        case voiceTranscript(roomId: String, speakerId: String, text: String)
        // Stage + spatial rooms.
        case stageState(conversationId: String, raw: [String: Any])
        case stageEnded(conversationId: String)
        case spaceState(conversationId: String, raw: [String: Any])
        // Call signaling (generic - includes call:reject).
        case callSignal(event: String, raw: [String: Any])
        // 3-d - GROUP call signaling (gcall:* family, mesh). Same envelope
        // shape as callSignal; the session routes it to the group engine.
        case groupCallSignal(event: String, raw: [String: Any])
        /// Wave 8 - the relay refused our join because the PRESENTED session
        /// token failed verification (invalid/rotated). The server disconnects
        /// right after emitting this; the session layer reacts (clears the
        /// Keychain token, drops the token from future joins, honest toast).
        case joinError(message: String)
    }

    public private(set) var isJoined = false
    private let manager: SocketManager
    private let socket: SocketIOClient
    /// Last joined identity - re-emitted on every (re)connect.
    private var lastUserId: String?
    /// Wave 8 - the session token riding the join payload. A PRESENT token
    /// is verified server-side (invalid → join:error + disconnect); token-
    /// less joins stay accepted (web migration parity). `updateToken` lets
    /// the session drop a rotated token without tearing the client down.
    private var lastToken: String?

    public convenience init(socketURL: URL) {
        self.init(socketURL: socketURL, requiresSignedOrigin: false)
    }

    init(socketURL: URL, requiresSignedOrigin: Bool) {
        self.requiresSignedOrigin = requiresSignedOrigin
        // Reconnect backoff - W0-PLAN parity with Android (800ms → 5s cap;
        // the Swift client is integer-seconds: 1s → exponential 1.5^n with
        // jitter, clamped at 5s). reconnects(true) keeps retrying forever.
        // `.connectParams` appends XTransformPort=3003 to every poll/WS request
        // - the edge routes on the query (the /socket.io/ path rule 308s and
        // would break WS upgrades). Mirrors Android PulseSocketClient exactly;
        // a direct relay server ignores the extra query key.
        var config: SocketIOClientConfiguration = [
            .handleQueue(.main), .log(false), .reconnects(true),
            .reconnectWait(1), .reconnectWaitMax(5),
            .connectParams(["XTransformPort": "3003"]),
        ]
        if requiresSignedOrigin {
            // Socket.IO 16 applies sessionDelegate to URLSession polling,
            // not the separate WebSocket engine. Bound credentials use only
            // the transport on which redirects can be refused.
            config.insert(.forcePolling(true))
            config.insert(.sessionDelegate(SignedGatewayNoRedirect()))
        }
        manager = SocketManager(socketURL: socketURL, config: config)
        socket = manager.defaultSocket
    }

    public var signals: ((Signal) -> Void)?
    var mayJoin: (() -> Bool)?
    private let requiresSignedOrigin: Bool

    public func connect(userId: String, token: String? = nil) {
        // SDK handlers/state must be accessed only on manager.handleQueue.
        // A second explicit connect must not accumulate duplicate event handlers.
        if lastUserId == userId, lastToken == token, socket.status == .connected { return }
        socket.removeAllHandlers()
        if lastUserId != nil { socket.disconnect() }
        lastUserId = userId
        lastToken = token
        isJoined = false
        signals?(.connectionState(connected: false))

        socket.on(clientEvent: .connect) { [weak self] _, _ in
            guard let self else { return }
            // Re-join on the FIRST connect and on every successful reconnect
            // (socket.io fires a fresh .connect for each one). Without the
            // re-emit the server drops us from presence + user rooms.
            guard let payload = self.joinPayload() else {
                self.disconnect()
                return
            }
            self.socket.emit("join", payload)
            // A transport connection is not a joined user room. Wait for joined.
            self.isJoined = false
            self.signals?(.connectionState(connected: false))
        }
        socket.on(clientEvent: .disconnect) { [weak self] _, _ in
            self?.isJoined = false
            self?.signals?(.connectionState(connected: false))
        }
        socket.on(clientEvent: .reconnect) { [weak self] _, _ in
            // v16 emits reconnect while DISCONNECTED; emit() rejects rather than
            // buffers. The next .connect sends join exactly once.
            self?.isJoined = false
            self?.signals?(.connectionState(connected: false))
        }

        // Wave 8 - token gate refusal. The relay emits
        // { error: "Session token is invalid or has been rotated. Log in again."
        // } and disconnects us; the session layer consumes the signal.
        socket.on("join:error") { [weak self] data, _ in
            let obj = data.first as? [String: Any]
            let message = obj?["error"] as? String
                ?? "Session token is invalid or has been rotated. Log in again."
            self?.isJoined = false
            self?.signals?(.connectionState(connected: false))
            self?.signals?(.joinError(message: message))
        }

        socket.on("joined") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any],
                  let ids = obj["onlineUserIds"] as? [String] else { return }
            self?.isJoined = true
            self?.signals?(.joined(onlineUserIds: ids))
            self?.signals?(.connectionState(connected: true))
        }
        socket.on("presence:snapshot") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any],
                  let ids = obj["onlineUserIds"] as? [String] else { return }
            self?.signals?(.presenceSnapshot(onlineUserIds: ids))
        }

        // message relay family
        socket.on("message:new") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.messageNew(conversationId: Self.conversationId(in: obj), raw: obj))
        }
        socket.on("message:deleted") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.messageDeleted(conversationId: Self.conversationId(in: obj), raw: obj))
        }
        socket.on("message:react") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.messageReact(conversationId: Self.conversationId(in: obj), raw: obj))
        }
        for relayEvent in ["message:edited", "message:pinned", "message:viewed", "poll:voted", "link:preview", "translation:added"] {
            socket.on(relayEvent) { [weak self] data, _ in
                guard let obj = data.first as? [String: Any] else { return }
                self?.signals?(.messageEnvelope(event: relayEvent, conversationId: Self.conversationId(in: obj), raw: obj))
            }
        }
        socket.on("private-feeds:changed") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any], let owner = obj["userId"] as? String else { return }
            self?.signals?(.privateFeedsChanged(userId: owner))
        }
        // Section 13 item 7 - { userId, revision }; the revision decodes
        // tolerantly (absent/non-numeric → nil, the handler re-pulls anyway).
        socket.on("settings:changed") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any], let owner = obj["userId"] as? String else { return }
            let revision = (obj["revision"] as? NSNumber)?.int64Value
            self?.signals?(.settingsChanged(userId: owner, revision: revision))
        }
        socket.on("saved:changed") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any], let owner = obj["userId"] as? String,
                  let id = obj["messageId"] as? String, !id.isEmpty else { return }
            self?.signals?(.savedChanged(userId: owner, messageId: id))
        }
        socket.on("conversation:updated") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            let conversationId = (obj["conversationId"] as? String)
                ?? (obj["conversation"] as? [String: Any]).flatMap { $0["id"] as? String }
                ?? ""
            self?.signals?(.conversationUpdated(conversationId: conversationId, raw: obj))
        }

        socket.on("message:read") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            // W1-DATA-B - the watermark model: the relay carries the bumped
            // participant lastReadAt; parse it tolerantly (older relays omit
            // it and callers fall back to "now").
            self?.signals?(.messageRead(
                conversationId: obj["conversationId"] as? String ?? "",
                userId: obj["userId"] as? String ?? "",
                lastReadAt: obj["lastReadAt"] as? String,
                messageIds: obj["messageIds"] as? [String] ?? [],
                readerMembershipId: obj["readerMembershipId"] as? String,
                all: obj["all"] as? Bool ?? false,
            ))
        }
        socket.on("typing") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.typing(
                conversationId: obj["conversationId"] as? String ?? "",
                userId: obj["userId"] as? String ?? "",
                userName: obj["userName"] as? String ?? "",
                isTyping: obj["isTyping"] as? Bool ?? false,
            ))
        }

        // voice rooms
        socket.on("voice:roster") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            let roster = obj["roster"] as? [[String: Any]] ?? []
            self?.signals?(.voiceRoster(
                conversationId: obj["conversationId"] as? String ?? "",
                roster: roster,
            ))
        }
        socket.on("voice:ptt") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            // W5-f - the relay emits `on` (voice:ptt { conversationId, userId,
            // on }, mini-services/pulse-socket/index.ts L922-926); the legacy
            // `active` key stays a tolerant fallback so the speaking ring
            // never silently dies on either shape.
            self?.signals?(.voicePtt(
                conversationId: obj["conversationId"] as? String ?? "",
                userId: obj["userId"] as? String ?? "",
                active: (obj["on"] as? Bool) ?? (obj["active"] as? Bool) ?? false,
            ))
        }
        socket.on("voice:chunk") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.voiceChunk(
                conversationId: obj["conversationId"] as? String ?? "",
                userId: obj["userId"] as? String ?? "",
                seq: obj["seq"] as? Int ?? 0,
                data: obj["data"] as? String ?? "",
            ))
        }
        socket.on("voice:transcript") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.voiceTranscript(
                roomId: obj["conversationId"] as? String ?? "",
                speakerId: obj["userId"] as? String ?? "",
                text: obj["text"] as? String ?? "",
            ))
        }

        // stage + spatial rooms
        socket.on("stage:state") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.stageState(conversationId: obj["conversationId"] as? String ?? "", raw: obj))
        }
        socket.on("stage:ended") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.stageEnded(conversationId: obj["conversationId"] as? String ?? ""))
        }
        socket.on("space:state") { [weak self] data, _ in
            guard let obj = data.first as? [String: Any] else { return }
            self?.signals?(.spaceState(conversationId: obj["conversationId"] as? String ?? "", raw: obj))
        }

        // call signaling (offer/answer/ice/reject/cancel/hangup)
        // R56: offer/answer are ACKNOWLEDGED TRANSACTIONS on the relay (the
        // journaled replay contract, call-journal.ts) - the ack completes the
        // delivery receipt; no-op when no ack was requested.
        for event in ["call:offer", "call:answer", "call:ice", "call:reject", "call:cancel", "call:hangup"] {
            socket.on(event) { [weak self] data, ack in
                guard let obj = data.first as? [String: Any] else { return }
                self?.signals?(.callSignal(event: event, raw: obj))
                if event == "call:offer" || event == "call:answer" { ack.with([]) }
            }
        }

        // 3-d - group call signaling (mesh)
        // gcall:ring/state/offer/answer/ice/leave/ended/full. The relay
        // emits offer/answer/ice TARGETED (roomOf(to)); state/ring/ended/
        // full broadcast to the call room / user rooms. gcall:leave is
        // C→S only - the handler below simply never fires against the
        // current relay (kept for symmetry + forward tolerance).
        for event in ["gcall:ring", "gcall:state", "gcall:offer", "gcall:answer", "gcall:ice", "gcall:leave", "gcall:ended", "gcall:full"] {
            socket.on(event) { [weak self] data, _ in
                guard let obj = data.first as? [String: Any] else { return }
                self?.signals?(.groupCallSignal(event: event, raw: obj))
            }
        }

        socket.connect()
    }

    /// A session-bound connection must present its original credential on
    /// every join. Standalone relay clients retain their explicit public API.
    private func joinPayload() -> [String: Any]? {
        guard let lastUserId else { return nil }
        if requiresSignedOrigin {
            guard mayJoin?() == true, let lastToken, !lastToken.isEmpty else { return nil }
            return ["userId": lastUserId, "token": lastToken]
        }
        var payload: [String: Any] = ["userId": lastUserId]
        if let lastToken, !lastToken.isEmpty { payload["token"] = lastToken }
        return payload
    }

    /// Clearing a session-bound token prevents it from joining again.
    public func updateToken(_ token: String?) {
        lastToken = token
    }

    public func emitTyping(recipients: [String], conversationId: String, userId: String, userName: String, isTyping: Bool) {
        guard isJoined, mayJoin?() != false, socket.status == .connected,
              lastUserId == userId, !recipients.isEmpty else { return }
        socket.emit("typing", [
            "recipients": recipients,
            "conversationId": conversationId,
            "userId": userId,
            "userName": userName,
            "isTyping": isTyping,
        ])
    }

    /// W3-b - emit one C→S call signaling event (call:offer / call:answer /
    /// call:ice / call:reject / call:cancel / call:hangup - and, 3-d, the
    /// gcall:* family; the emit path is the same generic funnel). The payload
    /// shape is built by CallWire / GroupCallWire (unit-tested against the
    /// relay's validation). Socket.IO v16 rejects emits while disconnected;
    /// call owners must not assume signaling is a durable offline queue.
    /// True means handed to the connected transport, NOT a relay/peer acknowledgement.
    @discardableResult
    public func emitCallSignal(event: String, payload: [String: Any]) -> Bool {
        guard isJoined, mayJoin?() != false, socket.status == .connected else { return false }
        socket.emit(event, payload)
        return true
    }

    // W5-f - voice rooms / stage / space (typed emit helpers)
    //
    // All 14 C→S rooms events. Payloads come from VoiceRoomWire (pure,
    // unit-tested in VoiceRoomWireTests - the EXACT shapes the relay
    // validates). Best-effort like emitTyping: disconnected emits are rejected,
    // not replayed on reconnect. Room owners rejoin after relay readiness.

    public func emitVoiceJoin(conversationId: String, userId: String, name: String, username: String?, color: String?) {
        emitRoomSignal(event: PulseSocketEvents.voiceJoin.rawValue, payload: VoiceRoomWire.voiceJoin(
            conversationId: conversationId, userId: userId, name: name, username: username, color: color,
        ))
    }

    public func emitVoiceLeave(conversationId: String) {
        emitRoomSignal(event: PulseSocketEvents.voiceLeave.rawValue, payload: VoiceRoomWire.voiceLeave(conversationId: conversationId))
    }

    public func emitVoicePtt(conversationId: String, userId: String, on: Bool) {
        emitRoomSignal(event: PulseSocketEvents.voicePtt.rawValue, payload: VoiceRoomWire.voicePtt(
            conversationId: conversationId, userId: userId, on: on,
        ))
    }

    public func emitVoiceChunk(conversationId: String, userId: String, seq: Int, data: String) {
        emitRoomSignal(event: PulseSocketEvents.voiceChunk.rawValue, payload: VoiceRoomWire.voiceChunk(
            conversationId: conversationId, userId: userId, seq: seq, data: data,
        ))
    }

    public func emitVoiceTranscript(conversationId: String, userId: String, text: String) {
        emitRoomSignal(event: PulseSocketEvents.voiceTranscript.rawValue, payload: VoiceRoomWire.voiceTranscript(
            conversationId: conversationId, userId: userId, text: text,
        ))
    }

    public func emitStageJoin(conversationId: String, userId: String, name: String, username: String?, color: String?, asHost: Bool) {
        emitRoomSignal(event: PulseSocketEvents.stageJoin.rawValue, payload: VoiceRoomWire.stageJoin(
            conversationId: conversationId, userId: userId, name: name, username: username, color: color, asHost: asHost,
        ))
    }

    public func emitStageHand(conversationId: String, userId: String, raised: Bool) {
        emitRoomSignal(event: PulseSocketEvents.stageHand.rawValue, payload: VoiceRoomWire.stageHand(
            conversationId: conversationId, userId: userId, raised: raised,
        ))
    }

    public func emitStageApprove(conversationId: String, byUserId: String, targetUserId: String) {
        emitRoomSignal(event: PulseSocketEvents.stageApprove.rawValue, payload: VoiceRoomWire.stageApprove(
            conversationId: conversationId, byUserId: byUserId, targetUserId: targetUserId,
        ))
    }

    public func emitStageMute(conversationId: String, byUserId: String, targetUserId: String) {
        emitRoomSignal(event: PulseSocketEvents.stageMute.rawValue, payload: VoiceRoomWire.stageMute(
            conversationId: conversationId, byUserId: byUserId, targetUserId: targetUserId,
        ))
    }

    public func emitStageEnd(conversationId: String, byUserId: String) {
        emitRoomSignal(event: PulseSocketEvents.stageEnd.rawValue, payload: VoiceRoomWire.stageEnd(
            conversationId: conversationId, byUserId: byUserId,
        ))
    }

    public func emitStageLeave(conversationId: String) {
        emitRoomSignal(event: PulseSocketEvents.stageLeave.rawValue, payload: VoiceRoomWire.stageLeave(conversationId: conversationId))
    }

    public func emitSpaceJoin(conversationId: String, userId: String, name: String, username: String?, color: String?) {
        emitRoomSignal(event: PulseSocketEvents.spaceJoin.rawValue, payload: VoiceRoomWire.spaceJoin(
            conversationId: conversationId, userId: userId, name: name, username: username, color: color,
        ))
    }

    public func emitSpaceMove(conversationId: String, x: Double, y: Double) {
        emitRoomSignal(event: PulseSocketEvents.spaceMove.rawValue, payload: VoiceRoomWire.spaceMove(
            conversationId: conversationId, x: x, y: y,
        ))
    }

    public func emitSpaceLeave(conversationId: String) {
        emitRoomSignal(event: PulseSocketEvents.spaceLeave.rawValue, payload: VoiceRoomWire.spaceLeave(conversationId: conversationId))
    }

    /// W5-f - generic rooms-event funnel for the session model (the socket
    /// is session-owned; mirrors emitCallSignal). Payloads are built by the
    /// pure VoiceRoomWire builders so the shape stays unit-tested.
    public func emitRoomSignal(event: String, payload: [String: Any]) {
        // A transport connection is not yet a joined user session. All typed
        // helpers and the session adapter share the same ready-only dispatch.
        emitCallSignal(event: event, payload: payload)
    }

    public func disconnect() {
        lastUserId = nil
        lastToken = nil
        isJoined = false
        signals?(.connectionState(connected: false))
        socket.disconnect()
        socket.removeAllHandlers()
    }

    /// SocketMessageEvent envelope: conversationId may sit at the top level or
    /// only inside `message` (tolerant, matching the relay's shapes).
    private static func conversationId(in obj: [String: Any]) -> String {
        if let direct = obj["conversationId"] as? String { return direct }
        let message = obj["message"] as? [String: Any]
        return message?["conversationId"] as? String ?? ""
    }
}
