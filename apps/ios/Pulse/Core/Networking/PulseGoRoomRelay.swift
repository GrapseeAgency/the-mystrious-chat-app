import Foundation

struct GoRoomAck: Decodable, Sendable {
    let version, order: Int
    let ownerId, conversationId, attempt, instance, event: String
    let active: Bool
    let voicePlaneVersion: Int?
    let stageHostReviewVersion: Int?
    let stageRetired: Bool?
}

struct GoRoomPage: Sendable, Decodable {
    struct Peer: Sendable, Decodable, Equatable {
        let id, userId, name, username, color, admission: String
        let joinedAt: Int64
        let moderationProof: String?
        var raw: [String: Any] {
            var values: [String: Any] = ["id": id, "userId": userId, "name": name, "username": username,
                                         "color": color, "joinedAt": joinedAt]
            if let moderationProof { values["moderationProof"] = moderationProof }
            return values
        }
    }
    struct Stage: Sendable, Decodable, Equatable {
        let conversationId: String
        let host: Peer?
        let hands, listeners, speakers: [Peer]
        let listenerCount: Int
        let hostReview: String?
        var raw: [String: Any] {
            var values: [String: Any] = ["conversationId": conversationId, "host": host.map { $0.raw as Any } ?? NSNull(),
             "hands": hands.map(\.raw), "listeners": listeners.map(\.raw), "speakers": speakers.map(\.raw),
             "listenerCount": listenerCount]
            if let hostReview { values["hostReview"] = hostReview }
            return values
        }
    }
    struct Player: Sendable, Decodable, Equatable {
        let id, name, color: String
        let x, y: Double
        var raw: [String: Any] { ["id": id, "name": name, "color": color, "x": x, "y": y] }
    }
    struct Event: Sendable, Decodable {
        struct Payload: Sendable, Decodable {
            let conversationId, userId: String
            let seq: Int?
            let data, text: String?
        }
        let cursor: Int
        let event: String
        let payload: Payload
    }

    let version, next, revision: Int
    let ownerId, conversationId, attempt, instance: String
    let voiceJoined, spaceJoined, stageEnded: Bool
    let voice: [Peer]
    let talking: [String]
    let stage: Stage?
    let space: [Player]
    let events: [Event]

    func confirmed(owner: String, room: String, join: String, process: String, after: Int, since: Int) -> Bool {
        let roster = Set(voice.map(\.id))
        guard version == 1, ownerId == owner, conversationId == room, attempt == join, instance == process,
              next >= after, revision >= since, next <= (1 << 53), revision <= (1 << 53),
              voice.count <= 20, talking.count <= 20, space.count <= 20, events.count <= 12,
              roster.count == voice.count,
              voice.allSatisfy({ $0.id == $0.userId && !$0.name.isEmpty && validIdentity($0.id) &&
                  $0.admission.range(of: #"^[a-f0-9]{32}:[1-9][0-9]{0,15}$"#, options: .regularExpression) != nil }),
              voiceJoined ? roster.contains(owner) : (voice.isEmpty && events.isEmpty),
              Set(talking).count == talking.count, talking.allSatisfy(roster.contains),
              spaceJoined ? space.contains(where: { $0.id == owner }) : space.isEmpty,
              Set(space.map(\.id)).count == space.count,
              space.allSatisfy({ validIdentity($0.id) && (0...1).contains($0.x) && (0...1).contains($0.y) }) else { return false }
        if let stage {
            let all = ([stage.host].compactMap { $0 } + stage.speakers + stage.listeners)
            guard !stageEnded, stage.conversationId == room, all.count <= 20,
                  all.contains(where: { $0.id == owner }), Set(all.map(\.id)).count == all.count,
                  stage.hostReview.map({ stage.host == nil && validStageReview($0) }) ?? true,
                  stage.listenerCount == stage.listeners.count, stage.hands.count <= stage.listeners.count,
                  stage.hands.allSatisfy({ hand in stage.listeners.contains(where: {
                      $0.id == hand.id && $0.moderationProof == hand.moderationProof
                  }) }), (all + stage.hands).allSatisfy({ peer in
                      peer.moderationProof.map { stage.host?.id == owner && validStageReview($0) } ?? true
                  }) else { return false }
        }
        var cursor = after
        for event in events {
            let value = event.payload
            guard event.cursor > cursor, event.cursor <= next, value.conversationId == room,
                  roster.contains(value.userId) else { return false }
            switch event.event {
            case "voice:chunk":
                guard value.userId != owner, let seq = value.seq, seq > 0, seq <= (1 << 53),
                      let data = value.data, (4...10668).contains(data.utf8.count) else { return false }
            case "voice:transcript":
                guard let text = value.text, !text.isEmpty, text.unicodeScalars.count <= 280 else { return false }
            default: return false
            }
            cursor = event.cursor
        }
        return true
    }
}

private func validIdentity(_ value: String) -> Bool {
    value.range(of: #"^[A-Za-z0-9_-]{1,128}$"#, options: .regularExpression) != nil
}

private func validStageReview(_ value: String) -> Bool {
    value.range(of: #"^[a-f0-9]{32}:[1-9][0-9]{0,15}$"#, options: .regularExpression) != nil
}

@MainActor
final class PulseGoRoomRelay {
    private final class Seat {
        let room: String
        let attempt = UUID().uuidString.replacingOccurrences(of: "-", with: "").lowercased()
        var instance: String?
        var gate = 0
        var order = 0
        var voicePlaneVersion = false
        var confirmedStagePlane = false
        var reviewedStageHost = false
        var mediaSequence = 0
        var wanted: [String: [String: Any]] = [:]
        var rejoins = 0
        init(_ room: String) { self.room = room }
    }

    private struct Intent {
        let room, event: String
        let fields: [String: Any]
        let press: UUID?
        var reviewedSeat: Seat? = nil
        var reviewedAt: TimeInterval? = nil
    }
    private struct Audio {
        let seat: Seat
        let gate: Int
        let event: String
        let fields: [String: Any]
    }

    private let client: PulseAPIClient
    private let current: () -> Bool
    private let foreground: () -> Bool
    private let connection: (Bool) -> Void
    private let emit: (PulseSocketClient.Signal) -> Void
    private let transmitDenied: (String) -> Void
    private let moderationUnconfirmed: (String, String) -> Void
    private let roomUnavailable: (String) -> Void
    private let stageAttendanceUnavailable: (String) -> Void
    private var active: Seat?
    private var controls: [Intent] = []
    private var audio: [Audio] = []
    private var writer, reader, recovery: Task<Void, Never>?
    private var writerID = UUID(), readerID = UUID(), lastPress = UUID()
    private var online: Bool?
    private var chatReachable = false
    private var stopped = false

    init(client: PulseAPIClient, current: @escaping () -> Bool, foreground: @escaping () -> Bool,
         connection: @escaping (Bool) -> Void, emit: @escaping (PulseSocketClient.Signal) -> Void,
         transmitDenied: @escaping (String) -> Void, roomUnavailable: @escaping (String) -> Void,
         moderationUnconfirmed: @escaping (String, String) -> Void,
         stageAttendanceUnavailable: @escaping (String) -> Void) {
        self.client = client
        self.current = current
        self.foreground = foreground
        self.connection = connection
        self.emit = emit
        self.transmitDenied = transmitDenied
        self.roomUnavailable = roomUnavailable
        self.moderationUnconfirmed = moderationUnconfirmed
        self.stageAttendanceUnavailable = stageAttendanceUnavailable
    }

    private var canUse: Bool { !stopped && current() && foreground() }

    private func readiness(_ value: Bool) {
        guard !stopped, current(), online != value else { return }
        online = value
        connection(value)
    }

    func chatConnection(_ value: Bool) {
        chatReachable = value
        if canUse, active == nil { readiness(value) }
    }

    func foregroundChanged(_ isOn: Bool) {
        guard !stopped else { return }
        if !isOn {
            active?.gate = 0
            lastPress = UUID()
            controls.removeAll {
                ($0.event == "voice:ptt" && $0.fields["on"] as? Bool == true) ||
                $0.event == "stage:approve" || $0.event == "stage:mute" || $0.event == "stage:end" || $0.event == "stage:claim"
            }
            audio.removeAll()
            reader?.cancel(); reader = nil
            readiness(false)
        } else if let seat = active, seat.instance != nil {
            if seat.wanted["voice"] != nil {
                controls.insert(Intent(room: seat.room, event: "voice:ptt", fields: ["on": false], press: lastPress), at: 0)
                startWriter()
            }
            startReader(seat)
        } else { readiness(chatReachable) }
    }

    func stop() {
        // Gates are closed before cancelling transport callbacks.
        active?.gate = 0
        readiness(false)
        stopped = true
        writerID = UUID(); readerID = UUID()
        writer?.cancel(); reader?.cancel(); recovery?.cancel()
        writer = nil; reader = nil; recovery = nil
        active = nil; controls.removeAll(); audio.removeAll()
    }

    func enqueue(_ event: String, raw: [String: Any]) {
        guard !stopped, current(), let room = raw["conversationId"] as? String, validIdentity(room) else { return }
        var fields: [String: Any] = [:]
        var press: UUID?
        switch event {
        case "voice:chunk", "voice:transcript":
            guard canUse, let seat = active, seat.room == room else { return }
            if event == "voice:chunk" {
                guard seat.gate != 0, let data = raw["data"] as? String, (4...10668).contains(data.utf8.count),
                      let seq = raw["seq"] as? Int, seq > 0 else { return }
                fields = ["seq": seq, "data": data, "gate": seat.gate]
            } else {
                guard let text = raw["text"] as? String, !text.isEmpty, text.unicodeScalars.count <= 280 else { return }
                fields = ["text": text]
            }
            if audio.count >= 3 { audio.removeFirst() }
            audio.append(Audio(seat: seat, gate: seat.gate, event: event, fields: fields))
            startWriter()
            return
        case "voice:ptt":
            guard let on = raw["on"] as? Bool, !on || canUse else { return }
            lastPress = UUID(); press = lastPress
            active?.gate = 0
            audio.removeAll { $0.event == "voice:chunk" }
            controls.removeAll { $0.room == room && $0.event == "voice:ptt" }
            fields["on"] = on
        case "voice:join":
            guard let plane = raw["plane"] as? String, ["voice", "stage"].contains(plane) else { return }
            fields["plane"] = plane
        case "stage:join":
            if raw["restore"] as? Bool == true { fields["restore"] = true }
            active?.gate = 0
            audio.removeAll()
        case "stage:hand":
            guard let raised = raw["raised"] as? Bool else { return }
            fields["on"] = raised
        case "stage:approve", "stage:mute":
            guard let target = raw["targetUserId"] as? String, validIdentity(target),
                  let proof = raw["moderationProof"] as? String, validStageReview(proof) else {
                if canUse { moderationUnconfirmed(room, event) }
                return
            }
            fields["target"] = target
            fields["moderationProof"] = proof
        case "stage:end":
            guard let proof = raw["moderationProof"] as? String, validStageReview(proof) else {
                if canUse { moderationUnconfirmed(room, event) }
                return
            }
            fields["moderationProof"] = proof
        case "stage:claim":
            guard let proof = raw["hostReview"] as? String, validStageReview(proof) else {
                if canUse { moderationUnconfirmed(room, event) }
                return
            }
            fields["hostReview"] = proof
        case "space:move":
            guard let x = raw["x"] as? Double, let y = raw["y"] as? Double, x.isFinite, y.isFinite else { return }
            fields = ["x": min(1, max(0, x)), "y": min(1, max(0, y))]
            controls.removeAll { $0.room == room && $0.event == event }
        case "space:join", "voice:leave", "stage:leave", "space:leave": break
        default: return
        }
        guard canUse || event.hasSuffix(":leave") || event == "voice:ptt" else { return }
        if event.hasSuffix(":leave") || event == "stage:end" {
            if event != "space:leave" { active?.gate = 0 }
            audio.removeAll()
        }
        if controls.count >= 28 {
            // Coalesce only lossy controls, never discard a release to send
            // another potentially stale edge.
            controls.removeAll { $0.event == "space:move" || $0.event == "stage:hand" }
            if controls.count >= 28 && !event.hasSuffix(":leave") && event != "voice:ptt" { return }
            if controls.count >= 32 { return }
        }
        var intent = Intent(room: room, event: event, fields: fields, press: press)
        if ["stage:approve", "stage:mute", "stage:end", "stage:claim"].contains(event) {
            guard let seat = active, seat.room == room, seat.instance != nil else {
                moderationUnconfirmed(room, event)
                return
            }
            intent.reviewedSeat = seat
            intent.reviewedAt = ProcessInfo.processInfo.systemUptime
        }
        controls.append(intent)
        startWriter()
    }

    private func startWriter() {
        guard writer == nil else { return }
        let ticket = UUID()
        writerID = ticket
        writer = Task { [weak self] in
            guard let self else { return }
            defer { if self.writerID == ticket { self.writer = nil } }
            while !Task.isCancelled, self.current(), !self.stopped {
                if !self.controls.isEmpty { await self.process(self.controls.removeFirst()) }
                else if !self.audio.isEmpty {
                    let audio = self.audio.removeFirst()
                    guard self.canUse, self.active === audio.seat, let instance = audio.seat.instance,
                          audio.event != "voice:chunk" || (audio.gate > 0 && audio.gate == audio.seat.gate) else { continue }
                    var fields = audio.fields
                    if audio.event == "voice:chunk" {
                        audio.seat.mediaSequence += 1
                        fields["seq"] = audio.seat.mediaSequence
                    }
                    _ = try? await self.client.goRoomCommand(room: audio.seat.room, attempt: audio.seat.attempt, instance: instance,
                        name: audio.event, order: 0, fields: fields)
                } else { return }
            }
        }
    }

    private func retireStage(_ seat: Seat) {
        let requested = seat.wanted.removeValue(forKey: "stage") != nil
        if seat.wanted["voice"]?["plane"] as? String == "stage" { seat.wanted["voice"] = nil }
        seat.confirmedStagePlane = false
        seat.gate = 0
        audio.removeAll()
        controls.removeAll { $0.room == seat.room && ($0.event.hasPrefix("stage:") ||
            ($0.event == "voice:join" && $0.fields["plane"] as? String == "stage")) }
        if requested { stageAttendanceUnavailable(seat.room) }
    }

    private func process(_ work: Intent) async {
        let kind = String(work.event.prefix(while: { $0 != ":" }))
        let joins = work.event.hasSuffix(":join")
        let leaves = work.event.hasSuffix(":leave")
        guard canUse || leaves || (work.event == "voice:ptt" && work.fields["on"] as? Bool == false) else { return }
        if active == nil, joins { active = Seat(work.room) }
        guard let seat = active, seat.room == work.room else { return }
        if let reviewed = work.reviewedSeat, let at = work.reviewedAt,
           reviewed !== seat || ProcessInfo.processInfo.systemUptime - at > 4 {
            moderationUnconfirmed(work.room, work.event)
            return
        }
        if joins { seat.wanted[kind] = work.fields }
        if leaves {
            seat.wanted[kind] = nil
            if work.event == "stage:leave" { seat.wanted["voice"] = nil }
        }
        let restoringStage = work.event == "stage:join" && work.fields["restore"] as? Bool == true
        if restoringStage && (seat.instance == nil || !seat.confirmedStagePlane) {
            retireStage(seat)
            if seat.wanted.isEmpty {
                active = nil
                reader?.cancel(); reader = nil
                readiness(canUse && chatReachable)
            }
            return
        }
        if work.event == "voice:ptt", work.fields["on"] as? Bool == true, work.press != lastPress { return }
        if work.event == "voice:join", (work.fields["plane"] as? String == "stage") != seat.confirmedStagePlane { return }
        let wasNew = seat.instance == nil
        seat.order += 1
        let order = seat.order
        var wireFields = work.fields
        if work.event == "voice:join" && !seat.voicePlaneVersion { wireFields.removeValue(forKey: "plane") }
        if restoringStage && !seat.reviewedStageHost { wireFields.removeValue(forKey: "restore") }
        do {
            let reply = try await client.goRoomCommand(room: work.room, attempt: seat.attempt, instance: seat.instance,
                name: work.event, order: order, fields: wireFields)
            guard !Task.isCancelled, current(), !stopped, active === seat else { return }
            seat.instance = reply.instance
            seat.voicePlaneVersion = seat.voicePlaneVersion || reply.voicePlaneVersion == 1
            seat.reviewedStageHost = seat.reviewedStageHost || reply.stageHostReviewVersion == 1
            if work.event == "stage:join" { seat.confirmedStagePlane = reply.stageRetired != true }
            if reply.stageRetired == true { retireStage(seat) }
            if work.event == "stage:leave" { seat.confirmedStagePlane = false }
            if work.event == "voice:ptt", work.press == lastPress, work.fields["on"] as? Bool == true, canUse {
                seat.gate = order
            }
            if !reply.active {
                active = nil; seat.gate = 0
                reader?.cancel(); reader = nil
                readiness(canUse && chatReachable)
            } else if (wasNew || reader == nil) && canUse { startReader(seat) }
        } catch {
            guard !Task.isCancelled, current(), !stopped, active === seat else { return }
            let status = (error as? PulseAPIClient.Failure)?.status
            if canUse && ["stage:approve", "stage:mute", "stage:end", "stage:claim"].contains(work.event) {
                moderationUnconfirmed(work.room, work.event)
            }
            if work.event == "voice:ptt", work.fields["on"] as? Bool == true, work.press == lastPress {
                transmitDenied(work.room)
            }
            if wasNew || [401, 404, 410].contains(status ?? 0) {
                seat.gate = 0
                readiness(false)
                retry(seat, status: status)
            }
        }
    }

    private func retry(_ original: Seat, status: Int?) {
        guard canUse, recovery == nil, active === original else { return }
        if original.rejoins >= 3 || [401, 403, 404].contains(status ?? 0) {
            active = nil; original.gate = 0
            reader?.cancel(); reader = nil
            readiness(false)
            roomUnavailable(original.room)
            return
        }
        if original.wanted.isEmpty {
            active = nil
            readiness(chatReachable)
            return
        }
        original.rejoins += 1
        let seat: Seat
        if status == 410 {
            retireStage(original)
            if original.wanted.isEmpty {
                active = nil
                reader?.cancel(); reader = nil
                readiness(canUse && chatReachable)
                return
            }
            seat = Seat(original.room)
            seat.wanted = original.wanted; seat.rejoins = original.rejoins
            active = seat
        } else { seat = original }
        recovery = Task { [weak self, weak seat] in
            defer { self?.recovery = nil }
            try? await Task.sleep(nanoseconds: UInt64(seat?.rejoins ?? 1) * 500_000_000)
            guard let self, let seat, self.canUse, self.active === seat, !Task.isCancelled else { return }
            for mode in ["stage", "voice", "space"] {
                if var fields = seat.wanted[mode] {
                    if mode == "stage" { fields["restore"] = true }
                    self.controls.append(Intent(room: seat.room, event: mode + ":join", fields: fields, press: nil))
                }
            }
            self.startWriter()
        }
    }

    private func startReader(_ seat: Seat) {
        guard let instance = seat.instance, canUse else { return }
        reader?.cancel()
        let ticket = UUID()
        readerID = ticket
        reader = Task { [weak self, weak seat] in
            guard let self, let seat else { return }
            defer { if self.readerID == ticket { self.reader = nil } }
            var previous: GoRoomPage?
            var after = 0, revision = 0, failures = 0
            var skipBacklog = true
            while self.canUse, self.active === seat, self.readerID == ticket, !Task.isCancelled {
                do {
                    let page = try await self.client.goRoomFeed(room: seat.room, attempt: seat.attempt, instance: instance,
                        after: after, revision: revision, skipBacklog: skipBacklog)
                    guard self.canUse, self.active === seat, self.readerID == ticket, !Task.isCancelled else { return }
                    self.readiness(true)
                    if page.stageEnded && previous?.stageEnded != true {
                        self.enqueue("stage:leave", raw: ["conversationId": seat.room])
                        self.emit(.stageEnded(conversationId: seat.room))
                    }
                    if let stage = page.stage, stage != previous?.stage {
                        self.emit(.stageState(conversationId: seat.room, raw: stage.raw))
                    }
                    if !page.voiceJoined && previous?.voiceJoined == true {
                        self.emit(.voiceRoster(conversationId: seat.room, roster: []))
                    }
                    if page.voiceJoined {
                        if page.voice != previous?.voice {
                            let prior = Dictionary(uniqueKeysWithValues: (previous?.voice ?? []).map { ($0.id, $0.admission) })
                            let rotated = Set(page.voice.filter { peer in
                                peer.id != self.client.userId && prior[peer.id].map { $0 != peer.admission } == true
                            }.map(\.id))
                            if !rotated.isEmpty {
                                self.emit(.voiceRoster(conversationId: seat.room, roster: page.voice.filter { !rotated.contains($0.id) }.map(\.raw)))
                            }
                            self.emit(.voiceRoster(conversationId: seat.room, roster: page.voice.map(\.raw)))
                        }
                        let before = Set(previous?.talking ?? []), now = Set(page.talking)
                        for id in before.subtracting(now) { self.emit(.voicePtt(conversationId: seat.room, userId: id, active: false)) }
                        for id in now.subtracting(before) { self.emit(.voicePtt(conversationId: seat.room, userId: id, active: true)) }
                    }
                    if page.spaceJoined && page.space != previous?.space {
                        self.emit(.spaceState(conversationId: seat.room, raw: ["conversationId": seat.room, "players": page.space.map(\.raw)]))
                    }
                    for event in page.events {
                        guard self.canUse, self.active === seat else { return }
                        let p = event.payload
                        if event.event == "voice:chunk", let seq = p.seq, let data = p.data {
                            self.emit(.voiceChunk(conversationId: seat.room, userId: p.userId, seq: seq, data: data))
                        } else if event.event == "voice:transcript", let text = p.text {
                            self.emit(.voiceTranscript(roomId: seat.room, speakerId: p.userId, text: text))
                        }
                    }
                    after = page.next; revision = page.revision; previous = page; failures = 0; skipBacklog = false
                } catch {
                    guard self.canUse, self.active === seat, self.readerID == ticket, !Task.isCancelled else { return }
                    let status = (error as? PulseAPIClient.Failure)?.status
                    failures += 1
                    if status == 409 && failures < 4 { try? await Task.sleep(nanoseconds: 120_000_000); continue }
                    previous = nil; seat.gate = 0; skipBacklog = true
                    self.lastPress = UUID()
                    self.audio.removeAll()
                    self.readiness(false)
                    if let status, [401, 403, 404, 410].contains(status) {
                        self.retry(seat, status: status)
                        return
                    }
                    if failures >= 8 {
                        self.retry(seat, status: status)
                        return
                    }
                    try? await Task.sleep(nanoseconds: UInt64(min(failures, 10)) * 250_000_000)
                }
            }
        }
    }
}
