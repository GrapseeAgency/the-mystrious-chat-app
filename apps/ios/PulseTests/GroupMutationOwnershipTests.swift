import XCTest
@testable import Pulse

private final class GroupReplyProtocol: URLProtocol {
    override class func canInit(with request: URLRequest) -> Bool { request.url?.host == "groups.test" }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func startLoading() {
        let path = request.url!.path
        let body: String
        if path.contains("/channels/") {
            if path.contains("/confirmed/") {
                body = request.httpMethod == "DELETE" ? #"{"ok":true,"memberCount":0}"# : #"{"already":false,"memberCount":2}"#
            } else if path.contains("/wrong/") {
                body = request.httpMethod == "DELETE" ? #"{"ok":false,"memberCount":1}"# : #"{"already":false,"memberCount":0}"#
            } else { body = "{}" }
        } else if path.hasSuffix("/disappearing") {
            if path.contains("/confirmed/") { body = #"{"conversation":{"id":"confirmed","isGroup":true,"members":[{"id":"me","name":"Me","color":"amber"}],"ttlSeconds":86400,"ttlRevision":8},"timerReceipt":{"version":1,"conversationId":"confirmed","userId":"me","previousTtlSeconds":0,"previousTtlRevision":7,"ttlSeconds":86400,"ttlRevision":8}}"# }
            else if path.contains("/wrong/") { body = #"{"conversation":{"id":"other","isGroup":true,"members":[],"ttlSeconds":86400}}"# }
            else { body = #"{"conversation":{"id":"missing","isGroup":true,"members":[]}}"# }
        } else if path.contains("/confirmed/") {
            if path.hasSuffix("/members") { body = #"{"added":[]}"# }
            else if path.hasSuffix("/slow-mode") { body = #"{"ok":true,"slowModeSeconds":5,"slowModeReceiptVersion":1,"conversationId":"confirmed","userId":"me","previousSeconds":0}"# }
            else { body = #"{"ok":true,"screenPrivacy":true}"# }
        } else if path.contains("/denied-privacy/") { body = #"{"ok":false,"screenPrivacy":true}"#
        } else if path.contains("/missing-ok/") { body = #"{"screenPrivacy":true}"#
        } else if path.contains("/wrong/") {
            if path.hasSuffix("/members") { body = #"{"added":["stranger"]}"# }
            else if path.hasSuffix("/slow-mode") { body = #"{"ok":true,"slowModeSeconds":0}"# }
            else { body = #"{"screenPrivacy":false}"# }
        } else { body = "{}" }
        client?.urlProtocol(self, didReceive: HTTPURLResponse(url: request.url!, statusCode: 200, httpVersion: nil, headerFields: ["Content-Type": "application/json"])!, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: Data(body.utf8))
        client?.urlProtocolDidFinishLoading(self)
    }
    override func stopLoading() {}
}

final class GroupMutationOwnershipTests: XCTestCase {
    func testClaimIsSynchronousAndRetiredCompletionCannotClearSuccessor() throws {
        var gate = PulseMutationGate()
        let owner = UUID()
        let first = try XCTUnwrap(gate.begin(owner: owner, resource: "group"))
        XCTAssertNil(gate.begin(owner: owner, resource: "group"))
        gate.cancel()
        let next = try XCTUnwrap(gate.begin(owner: owner, resource: "group"))
        XCTAssertFalse(gate.finish(first))
        XCTAssertTrue(gate.isCurrent(next, owner: owner, resource: "group"))
        XCTAssertTrue(gate.isBusy)
        XCTAssertTrue(gate.finish(next))
        XCTAssertFalse(gate.isBusy)
    }
    func testDifferentAccountOrRoomCannotAdoptAnAcknowledgement() throws {
        var gate = PulseMutationGate()
        let owner = UUID()
        let request = try XCTUnwrap(gate.begin(owner: owner, resource: "group"))
        XCTAssertFalse(gate.isCurrent(request, owner: UUID(), resource: "group"))
        XCTAssertFalse(gate.isCurrent(request, owner: owner, resource: "other"))
        gate.cancel()
        XCTAssertFalse(gate.isCurrent(request, owner: owner, resource: "group"))
    }
    func testDepartureRetiresOldEntriesWithoutPoppingANewerDestination() throws {
        let group = try JSONDecoder().decode(WireConversationSummary.self, from: Data(#"{"id":"group","isGroup":true,"members":[]}"#.utf8))
        let other = try JSONDecoder().decode(WireConversationSummary.self, from: Data(#"{"id":"other","isGroup":true,"members":[]}"#.utf8))
        let earlier = RoomRoute(conversation: group)
        let leaving = RoomRoute(conversation: group)
        let newer = RoomRoute(conversation: other)
        let reentry = RoomRoute(conversation: group)
        XCTAssertNotEqual(leaving, reentry)
        XCTAssertEqual(RoomRoute.retiring(leaving, from: [earlier, leaving, newer, reentry]), [newer, reentry])
        XCTAssertEqual(RoomRoute.retiring(leaving, from: [newer, reentry]), [newer, reentry])
        XCTAssertTrue(RoomRoute.retiring(leaving, from: [leaving]).isEmpty)
    }

    func testMissingOrMismatchedSettingsAndMemberAcknowledgementsAreRejected() async throws {
        let config = URLSessionConfiguration.ephemeral
        config.protocolClasses = [GroupReplyProtocol.self]
        let session = URLSession(configuration: config); defer { session.invalidateAndCancel() }
        let api = PulseAPIClient(baseURL: URL(string: "https://groups.test")!, userId: "me", authToken: "fixture-token", session: session)
        func reviewed(_ room: String) throws -> WireConversationSummary {
            try JSONDecoder().decode(WireConversationSummary.self, from: JSONSerialization.data(withJSONObject: [
                "id": room, "isGroup": true, "ttlSeconds": 0, "ttlRevision": 7,
                "members": [["id": "me", "name": "Me", "color": "amber"]]
            ]))
        }
        for room in ["missing", "wrong"] {
            do { _ = try await api.subscribeChannel(room); XCTFail("Unconfirmed channel join accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
            do { _ = try await api.unsubscribeChannel(room); XCTFail("Unconfirmed channel leave accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
            do { _ = try await api.setDisappearingTtl(room, userId: "me", ttlSeconds: 86400, reviewed: reviewed(room)); XCTFail("Unconfirmed TTL accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
            do { _ = try await api.addMembers(room, requesterId: "me", userIds: ["friend"]); XCTFail("Unconfirmed addition accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
            do { _ = try await api.setSlowMode(room, userId: "me", seconds: 5, reviewedSeconds: 0); XCTFail("Unconfirmed throttle accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
            do { _ = try await api.setMyScreenPrivacy(room, on: true); XCTFail("Unconfirmed preference accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
        }
        for room in ["denied-privacy", "missing-ok"] {
            do { _ = try await api.setMyScreenPrivacy(room, on: true); XCTFail("Unconfirmed privacy receipt accepted") }
            catch { XCTAssertEqual((error as? PulseAPIClient.Failure)?.kind, .server) }
        }
        let joined = try await api.subscribeChannel("confirmed")
        XCTAssertEqual(joined.already, false)
        let left = try await api.unsubscribeChannel("confirmed")
        XCTAssertEqual(left.ok, true)
        let current = try await api.setDisappearingTtl("confirmed", userId: "me", ttlSeconds: 86400, reviewed: reviewed("confirmed"))
        XCTAssertEqual(current.ttlSeconds, 86400)
        XCTAssertEqual(current.ttlRevision, 8)
        let added = try await api.addMembers("confirmed", requesterId: "me", userIds: ["friend"])
        XCTAssertEqual(added, []) // explicit duplicate-only success is not a missing acknowledgement
        let seconds = try await api.setSlowMode("confirmed", userId: "me", seconds: 5, reviewedSeconds: 0)
        XCTAssertEqual(seconds, 5)
        let privacy = try await api.setMyScreenPrivacy("confirmed", on: true)
        XCTAssertTrue(privacy)
    }
}
