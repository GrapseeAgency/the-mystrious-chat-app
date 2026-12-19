#if DEBUG && targetEnvironment(simulator)
import CryptoKit
import Foundation

/// Synthetic data for the simulator evidence scheme only. No socket, actual
/// keychain entry, writable account store, or listening port is involved.
/// The normal REST client still validates ownership and protected media
/// receipts before the existing native screens can display any fixture data.
enum PulseReferenceFixture {
    static let enabled = ProcessInfo.processInfo.arguments.contains("--pulse-reference-evidence")
        && ProcessInfo.processInfo.environment["PULSE_REFERENCE_EVIDENCE"] == "1"
    static let origin = URL(string: "https://pulse-reference.invalid")!
    static let token = "pulse-reference-simulator-only"
    static let viewer = PulseViewer(id: "reference-owner", name: "Sam Rivera", username: "sam",
        color: "amber", avatar: "/api/uploads/" + asset(5))
    static let defaults = UserDefaults(suiteName: "app.pulse.reference-evidence")!
    static let session: URLSession = {
        let configuration = URLSessionConfiguration.ephemeral
        configuration.protocolClasses = [PulseReferenceProtocol.self]
        configuration.urlCache = nil
        configuration.httpCookieStorage = nil
        configuration.urlCredentialStorage = nil
        return URLSession(configuration: configuration)
    }()

    private struct Person {
        let id: String
        let name: String
        let handle: String
        let avatar: Int
        let color: String
        var wire: [String: Any] {
            ["id": id, "name": name, "username": handle, "color": color,
             "avatar": "/api/uploads/" + PulseReferenceFixture.asset(avatar), "readMembershipId": id + "-member"]
        }
    }

    private static let people = [
        Person(id: "reference-owner", name: "Sam Rivera", handle: "sam", avatar: 5, color: "amber"),
        Person(id: "reference-maya", name: "Maya Chen", handle: "maya", avatar: 6, color: "rose"),
        Person(id: "reference-nora", name: "Nora Reed", handle: "nora", avatar: 7, color: "violet"),
        Person(id: "reference-elias", name: "Elias King", handle: "elias", avatar: 8, color: "orange"),
        Person(id: "reference-leila", name: "Leila James", handle: "leila", avatar: 9, color: "teal"),
        Person(id: "reference-noah", name: "Noah Park", handle: "noah", avatar: 10, color: "cyan")
    ]

    private static let album = "reference-album"
    private static let maya = "reference-maya-room"
    private static let stickers = "reference-sticker"
    private static let extraRooms = ["reference-group", "reference-elias-room", "reference-leila-room",
        "reference-noah-room", "reference-track-room", "reference-photo-room", "reference-quiet-room"]
    private static let groupNames = [album: "Weekend Crew", "reference-group": "Sunday Crew",
        "reference-track-room": "Trackside", "reference-photo-room": "Photo Walk",
        "reference-quiet-room": "Quiet Hours"]
    private static let roomIDs = [album, maya, stickers] + extraRooms
    private static let base: Date = Calendar.current.startOfDay(for: Date()).addingTimeInterval(-14 * 3600)

    private static func stamp(_ date: Date) -> String { ISO8601DateFormatter().string(from: date) }
    private static func at(_ minute: Int, seconds: Int = 0) -> String {
        stamp(base.addingTimeInterval(Double(minute * 60 + seconds)))
    }
    private static func asset(_ slot: Int) -> String {
        String(repeating: "0", count: 30) + String(format: "%02x", slot) + ".jpg"
    }
    private static let media: [String: Data] = {
        let env = ProcessInfo.processInfo.environment
        return Dictionary(uniqueKeysWithValues: (1...10).compactMap { slot -> (String, Data)? in
            guard let raw = env["PULSE_REFERENCE_IMAGE_\(slot)"], let data = Data(base64Encoded: raw),
                  !data.isEmpty, data.count < 40_000 else { return nil }
            return (asset(slot), data)
        })
    }()

    private static func message(_ room: String, _ index: Int, _ sender: Int, _ text: String,
                                minute: Int, seconds: Int = 0, kind: String = "text",
                                photo: Int? = nil) -> [String: Any] {
        var row: [String: Any] = [
            "id": "\(room)-message-\(index)", "conversationId": room,
            "senderId": people[sender].id, "sender": people[sender].wire, "content": text,
            "kind": kind, "createdAt": at(minute, seconds: seconds)
        ]
        if let photo { row["imagePath"] = "/api/uploads/" + asset(photo) }
        // The native fan renders a reaction only when its underlying messages
        // contain a real grouped wire reaction. No decorative badge or layout stub.
        if room == album && index == 5 {
            row["reactions"] = [["emoji": "heart", "userIds": [people[0].id, people[3].id], "count": 2]]
        }
        if kind == "sticker" { row["payload"] = #"{"emoji":"paw","pack":"expressions"}"# }
        if sender == 0 { row["readByMembershipIds"] = [people[1].id + "-member"] }
        return row
    }

    private static func rows(_ room: String) -> [[String: Any]] {
        switch room {
        case album:
            return [
                message(room, 1, 0, "Did you sort the camera roll?", minute: 3),
                message(room, 2, 3, "I thought Maya took them.", minute: 4),
                message(room, 3, 1, "Yep! I picked a few.", minute: 5),
                message(room, 4, 0, "Show us the good ones ✨", minute: 6),
                message(room, 5, 1, "", minute: 6, seconds: 2, kind: "image", photo: 1),
                message(room, 6, 1, "", minute: 6, seconds: 3, kind: "image", photo: 2),
                message(room, 7, 1, "", minute: 6, seconds: 4, kind: "image", photo: 3),
                message(room, 9, 3, "The first one is my favorite.", minute: 7),
                message(room, 10, 0, "Mine too!", minute: 8)
            ]
        case maya:
            return [
                message(room, 1, 1, "Did you ever sort the camera roll?", minute: 2),
                message(room, 2, 0, "Yeah, I picked a few.", minute: 4),
                message(room, 3, 1, "Send me the ones you kept ✨", minute: 5),
                message(room, 4, 0, "Here they are", minute: 6),
                message(room, 5, 0, "", minute: 6, seconds: 2, kind: "image", photo: 1),
                message(room, 6, 0, "", minute: 6, seconds: 3, kind: "image", photo: 2),
                message(room, 7, 0, "", minute: 6, seconds: 4, kind: "image", photo: 3),
                message(room, 8, 0, "", minute: 6, seconds: 5, kind: "image", photo: 4),
                message(room, 9, 1, "The first one is my favorite.", minute: 7),
                message(room, 10, 0, "Mine too!", minute: 8)
            ]
        case stickers:
            return [
                // An earlier received photo follows the same signed media path as the group album.
                message(room, 0, 2, "", minute: 0, kind: "image", photo: 2),
                message(room, 1, 2, "Are we still on for later?", minute: 1),
                message(room, 2, 0, "Yes! Same place as last time?", minute: 2),
                message(room, 3, 2, "By the window. I saved you a seat.", minute: 3),
                message(room, 7, 2, "Should I order for us?", minute: 3, seconds: 18),
                message(room, 4, 0, "paw", minute: 4, kind: "sticker"),
                message(room, 8, 0, "Only if I get the last dumpling.", minute: 4, seconds: 12),
                message(room, 5, 2, "See you there!", minute: 5),
                message(room, 9, 2, "I'll save you one.", minute: 5, seconds: 19),
                message(room, 6, 0, "On my way now", minute: 6)
            ]
        default:
            guard let index = extraRooms.firstIndex(of: room) else { return [] }
            let phrases = ["Are we still meeting Sunday?", "I sent you the boarding pass.",
                           "That spot looks perfect!", "Did the link work?", "Looks good to me.",
                           "You should see the full set.", "Talk tomorrow!"]
            return [message(room, 1, 3 + (index % 3), phrases[index], minute: -(index + 2) * 3)]
        }
    }

    private static func room(_ id: String) -> [String: Any]? {
        guard let index = roomIDs.firstIndex(of: id) else { return nil }
        let name = groupNames[id]
        let isGroup = name != nil
        let partner = id == maya ? 1 : id == stickers ? 2 : id == album ? 3
            : 3 + ((extraRooms.firstIndex(of: id) ?? 0) % 3)
        let members = isGroup ? [people[0], people[1], people[partner]] : [people[0], people[partner]]
        let last = rows(id).last
        var room: [String: Any] = [
            "id": id, "isGroup": isGroup, "members": members.map(\.wire), "createdAt": at(-120),
            "updatedAt": last?["createdAt"] as? String ?? at(0), "unreadCount": [2, 4, 6].contains(index) ? 2 : 0,
            "broadcastMode": false, "isSelf": false, "screenPrivacy": false, "myScreenPrivacy": false,
            "dmBlocked": false, "ttlSeconds": 0
        ]
        if let last { room["lastMessage"] = last }
        if let name { room["name"] = name }
        if index == 0 { room["pinnedAt"] = at(1) }
        return room
    }

    private static func stories() -> [[String: Any]] {
        let now = Date()
        let expiresAt = stamp(now.addingTimeInterval(12 * 3600))
        var groups: [[String: Any]] = []
        for index in 1...5 {
            let seen = index % 3 == 0
            let createdAt = stamp(now.addingTimeInterval(-Double(index) * 60))
            let story: [String: Any] = [
                "id": "reference-story-\(index)",
                "kind": "image",
                "imagePath": "/api/uploads/" + asset(5 + index),
                "createdAt": createdAt,
                "expiresAt": expiresAt,
                "viewedByMe": seen
            ]
            let group: [String: Any] = [
                "user": people[index].wire,
                "mine": false,
                "allSeen": seen,
                "stories": [story]
            ]
            var scoped=group
            if PulseUpdatesFixture.enabled, index==3 {
                scoped["stories"]=[story,["id":"reference-story-3-second","kind":"text","caption":"Elias after the rain.",
                    "createdAt":stamp(now.addingTimeInterval(-30)),"expiresAt":expiresAt,"viewedByMe":true]]
            }
            groups.append(scoped)
        }
        if PulseUpdatesFixture.enabled, ProcessInfo.processInfo.environment["PULSE_HISTORY_OWN"]=="1" {
            groups.insert(["user":people[0].wire,"mine":true,"allSeen":false,"stories":[[
                "id":"reference-story-owned","kind":"text","caption":"My live update.","createdAt":stamp(now.addingTimeInterval(-60)),
                "expiresAt":expiresAt,"viewedByMe":false]]],at:0)
        }
        return groups
    }

    struct Response {
        var status = 200
        var headers: [String: String]
        var data: Data
    }

    private static func json(_ body: [String: Any], status: Int = 200) -> Response {
        let data = (try? JSONSerialization.data(withJSONObject: body, options: [.sortedKeys])) ?? Data()
        return Response(status: status, headers: ["Content-Type": "application/json", "Cache-Control": "no-store"], data: data)
    }
    private static func image(_ key: String, _ headers: [String: String] = [:]) -> Response? {
        guard let data = media[key] else { return nil }
        return Response(headers: headers.merging(["Content-Type": "image/jpeg", "Cache-Control": "no-store",
            "Content-Length": "\(data.count)"]) { provided, _ in provided }, data: data)
    }

    static func respond(_ request: URLRequest) -> Response {
        let absent = json(["error": "No such synthetic fixture route"], status: 404)
        guard let url = request.url, let urlParts = URLComponents(url: url, resolvingAgainstBaseURL: false) else { return absent }
        let path = url.path
        let segments = path.split(separator: "/").map(String.init)
        let query = (urlParts.queryItems ?? []).reduce(into: [String: String]()) { $0[$1.name] = $1.value }
        let owner = viewer.id

        // Static Story rail assets use the ordinary upload URL/image loader.
        if request.httpMethod == "GET", segments.count == 3, segments[1] == "uploads" {
            return image(segments[2]) ?? absent
        }
        guard request.value(forHTTPHeaderField: "Authorization") == "Bearer " + token else {
            return json(["error": "Synthetic credential required"], status: 401)
        }
        if PulseUpdatesFixture.enabled,segments.starts(with:["api","v2","updates"]),
           let updates=PulseUpdatesFixture.response(request,segments,query:query,owner:owner,image:media[asset(1)]){return updates}
        if PulseUpdatesFixture.enabled,request.httpMethod=="GET",segments.count==5,
           segments.prefix(3).elementsEqual(["api","v2","stories"]),segments[4]=="presentation",
           query["requesterId"]==owner,let author=query["authorId"] {
            let exists=stories().contains{group in
                (group["user"] as? [String:Any])?["id"] as? String == author &&
                (group["stories"] as? [[String:Any]])?.contains(where:{$0["id"] as? String==segments[3]}) == true
            }
            guard exists else{return absent}
            // Only the synthetic current owner/story/author tuple gets a read
            // lease. Deliberately omit receiptPolicy: this is not a shared view.
            return json(["presentationVersion":1,"viewerId":owner,"storyId":segments[3],"authorId":author,
                         "allowed":true,"validForMs":7000])
        }
        if request.httpMethod == "GET" {
            switch path {
            case "/api/conversations":
                return json(["inboxVersion": 1, "ownerId": owner, "complete": true,
                    "conversations": roomIDs.compactMap(room)])
            case "/api/stories":
                let scope: [String: Any] = [
                    "version": 1,
                    "ownerId": owner,
                    "requestCursor": query["cursor"] ?? "",
                    "limit": Int(query["limit"] ?? "") ?? 60,
                    "includeVideo": true
                ]
                return json(["hasMore": false, "groups": stories(), "scope": scope])
            case "/api/folders":
                return json(["folderVersion": 1, "userId": owner, "folders": []])
            case "/api/calls":
                return json(["callHistoryVersion": 1, "ownerId": owner, "completeWindow": true, "items": []])
            case "/api/anuxeve/connections/incoming-count":
                return json(["ownerId": owner, "pendingCount": 0])
            case "/api/anuxeve/auth/session":
                return json(["ownerId": owner, "sessionProofVersion": 1, "user": ["id": owner]])
            default: break
            }
            if segments.count == 3, segments[1] == "users", let user = people.first(where: { $0.id == segments[2] }) {
                return json(["revision": 1, "user": user.wire, "profileScope": [
                    "version": 1, "viewerId": owner, "subjectId": user.id, "revision": 1
                ]])
            }
            if segments.count == 4, segments[1] == "anuxeve", segments[2] == "profile-avatar",
               let user = people.first(where: { asset($0.avatar) == segments[3] }),
               query["subject"].map({ $0 == user.id }) ?? true {
                return image(segments[3], ["X-Anuxeve-Avatar-Subject": user.id,
                    "X-Anuxeve-Avatar-Viewer": owner, "X-Anuxeve-Avatar-File": segments[3]]) ?? absent
            }
            if segments.count >= 3, segments[1] == "conversations", let detail = room(segments[2]) {
                let id = segments[2]
                let proof: [String: Any] = ["historyScopeVersion": 1, "ownerId": owner, "conversationId": id]
                if segments.count == 3 { return json(proof.merging(["conversation": detail]) { _, next in next }) }
                switch segments[3] {
                case "messages":
                    let all = rows(id)
                    let filter = all.filter { row in
                        let date = row["createdAt"] as? String ?? ""
                        return (query["before"].map { date < $0 } ?? true) &&
                            (query["since"].map { date > $0 } ?? true) &&
                            (query["syncFrom"].map { date >= $0 } ?? true)
                    }
                    let limit = max(1, Int(query["limit"] ?? "") ?? 200)
                    return json(proof.merging(["messages": Array(filter.reversed().prefix(limit)),
                        "hasMore": filter.count > limit, "total": all.count, "syncVersion": 1]) { _, next in next })
                case "pinned":
                    return json(["messages": [], "pinSnapshotVersion": 1, "ownerId": owner,
                        "roomId": id, "complete": true])
                case "read-intent":
                    return json(["readIntentVersion": 2, "conversationId": id, "userId": owner,
                        "readIntent": "reference-read-intent"])
                case "read-state":
                    return json(["readStateVersion": 1, "conversationId": id, "userId": owner, "unreadCount": 0])
                default: break
                }
            }
            if segments.count >= 6, segments[1] == "v2", segments[2] == "rooms", segments[4] == "attachments" {
                let roomID = segments[3], id = segments[5]
                guard let row = rows(roomID).first(where: { $0["id"] as? String == id }),
                      let path = row["imagePath"] as? String, let key = path.split(separator: "/").last.map(String.init),
                      let data = media[key], query["asset"] == key else { return absent }
                if segments.count == 7 && segments[6] == "photo-proof" {
                    return json(["photoProofVersion": 1, "viewerId": owner, "roomId": roomID, "messageId": id,
                        "threadRootId": "", "asset": key, "mediaType": "image/jpeg", "byteLength": data.count,
                        "sha256": SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()])
                }
                if segments.count == 6 && query["photo"] == "1" {
                    return image(key, ["X-Anuxeve-Photo-Room": roomID, "X-Anuxeve-Photo-Message": id,
                        "X-Anuxeve-Photo-Asset": key]) ?? absent
                }
            }
        }
        if request.httpMethod == "POST", segments.count == 4, segments[1] == "conversations",
           segments[3] == "read-state", room(segments[2]) != nil {
            let body = request.httpBody.flatMap { try? JSONSerialization.jsonObject(with: $0) as? [String: Any] }
            var receipt: [String: Any] = [
                "ok": true, "readReceiptVersion": 3, "conversationId": segments[2], "userId": owner,
                "readIntent": body?["readIntent"] as? String ?? "reference-read-intent",
                "mode": body?["mode"] as? String ?? "all", "lastReadAt": stamp(Date())
            ]
            receipt["messageId"] = body?["messageId"]
            return json(receipt)
        }
        return absent
    }
}

final class PulseReferenceProtocol: URLProtocol, @unchecked Sendable {
    override class func canInit(with request: URLRequest) -> Bool {
        // Once explicitly launched for evidence, the protocol denies any
        // unrelated URL the app might otherwise contact on startup.
        PulseReferenceFixture.enabled
    }

    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }

    override func startLoading() {
        guard let url = request.url, url.scheme == "https",
              url.host == PulseReferenceFixture.origin.host, url.port == nil,
              url.user == nil, url.password == nil else {
            client?.urlProtocol(self, didFailWithError: URLError(.notConnectedToInternet))
            return
        }
        let fixture = PulseReferenceFixture.respond(request)
        guard let response = HTTPURLResponse(url: url, statusCode: fixture.status, httpVersion: "HTTP/1.1",
            headerFields: fixture.headers) else {
            client?.urlProtocol(self, didFailWithError: URLError(.badServerResponse))
            return
        }
        client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: fixture.data)
        client?.urlProtocolDidFinishLoading(self)
    }

    override func stopLoading() {}
}
#endif
