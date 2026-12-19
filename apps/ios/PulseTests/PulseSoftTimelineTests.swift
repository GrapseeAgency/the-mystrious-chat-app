import XCTest
@testable import Pulse

final class PulseSoftTimelineTests: XCTestCase {
    private func row(_ id: String, _ time: String, changes: [String: Any] = [:]) throws -> WireChatMessage {
        let value: [String: Any] = ["id": id, "createdAt": time, "conversationId": "room",
                                    "senderId": "peer", "kind": "text", "content": "Hello"]
        return try JSONDecoder().decode(WireChatMessage.self, from: JSONSerialization.data(
            withJSONObject: value.merging(changes) { _, updated in updated }))
    }

    private let first = "2026-12-01T13:22:00Z"
    private let second = "2026-12-01T13:22:40Z"
    private let third = "2026-12-01T13:23:00Z"

    func testKeepsActualOrderAndJoinsOnlyNeighboringOrdinaryRows() throws {
        let rows = try [row("a", first), row("b", second), row("c", third)]
        XCTAssertEqual(PulseSoftTimeline.clusters(rows, unreadAt: nil), [
            .init(head: true, tail: false), .init(head: false, tail: false), .init(head: false, tail: true),
        ])
        XCTAssertEqual(PulseSoftTimeline.clusters(rows, unreadAt: 2), [
            .init(head: true, tail: false), .init(head: false, tail: true), .init(head: true, tail: true),
        ])
    }

    func testTransportAndPrivacyBoundaryRowsCannotShareVisualCluster() throws {
        let single = PulseCluster.Flags(head: true, tail: true)
        let changes: [[String: Any]] = [
            ["kind": "sticker", "payload": "{\"effect\":\"magic\"}"],
            ["senderId": "other"], ["topicId": "topic"], ["anon": true],
            ["expiresAt": "2026-12-02T13:22:45Z"], ["parentId": "reply"], ["viewOnce": true],
        ]
        for change in changes {
            let rows = try [row("a", first), row("b", second, changes: change), row("c", third)]
            XCTAssertEqual(PulseSoftTimeline.clusters(rows, unreadAt: nil), [single, single, single], "\(change)")
        }
        let reverse = try [row("later", second), row("earlier", first)]
        XCTAssertEqual(PulseSoftTimeline.clusters(reverse, unreadAt: nil), [single, single])
        let expectedJoin = [PulseCluster.Flags(head: true, tail: false), .init(head: false, tail: true)]
        let edge = try [row("a", first), row("edge", "2026-12-01T13:27:00Z")]
        XCTAssertEqual(PulseSoftTimeline.clusters(edge, unreadAt: nil), expectedJoin)
        let distant = try [row("a", first), row("late", "2026-12-01T13:27:01Z")]
        XCTAssertEqual(PulseSoftTimeline.clusters(distant, unreadAt: nil), [single, single])
        var utc = Calendar(identifier: .gregorian)
        utc.timeZone = try XCTUnwrap(TimeZone(secondsFromGMT: 0))
        let midnight = try [row("night", "2026-12-01T23:59:00Z"), row("day", "2026-12-02T00:01:00Z")]
        XCTAssertEqual(PulseSoftTimeline.clusters(midnight, unreadAt: nil, calendar: utc), [single, single])
    }

    func testThreadClustersRequireTheExactRootAndKeepRoomBoundaries() throws {
        let thread = ["parentId": "root"]
        let a = try row("a", first, changes: thread)
        let b = try row("b", second, changes: thread)
        let foreign = try row("c", third, changes: ["parentId": "other"])
        let single = PulseCluster.Flags(head: true, tail: true)
        XCTAssertFalse(PulseSoftTimeline.canJoin(a))
        XCTAssertTrue(PulseSoftTimeline.canJoin(a, parentID: "root"))
        XCTAssertEqual(PulseSoftTimeline.clusters([a, b, foreign], unreadAt: nil, parentID: "root"), [
            .init(head: true, tail: false), .init(head: false, tail: true), single,
        ])
        XCTAssertEqual(PulseSoftTimeline.clusters([a, b, foreign], unreadAt: 1, parentID: "root"),
                       [single, single, single])
    }

    func testPlainStickerAndTextShareOneBeatBeforeAndAfterAck() throws {
        let fields: [String: Any] = ["kind": "sticker", "content": "paw",
                                     "payload": #"{"emoji":"paw","pack":"basic"}"#]
        let pending = try row("local_stamp", first, changes: fields)
        let signed = try row("server_stamp", first, changes: fields)
        let text = try row("next", second)
        let pair = [PulseCluster.Flags(head: true, tail: false), .init(head: false, tail: true)]
        XCTAssertFalse(PulseSoftTimeline.canJoin(pending), "Only text gets joint bubble corners")
        XCTAssertTrue(PulseSoftTimeline.isLooseSticker(pending))
        XCTAssertEqual(PulseSoftTimeline.clusters([pending, text], unreadAt: nil), pair)
        XCTAssertEqual(PulseSoftTimeline.clusters([signed, text], unreadAt: nil), pair)
        let privateStamp = try row("private", first, changes: fields.merging(["viewOnce": true]) { _, new in new })
        XCTAssertFalse(PulseSoftTimeline.isLooseSticker(privateStamp))
        XCTAssertEqual(PulseSoftTimeline.clusters([privateStamp, text], unreadAt: nil),
                       [.init(head: true, tail: true), .init(head: true, tail: true)])
    }

    func testReplyDragMirrorsTheApproachTowardConversationCenter() {
        XCTAssertEqual(PulseSoftTimeline.replyDisplacement(31, mine: false, rightToLeft: false), 31)
        XCTAssertEqual(PulseSoftTimeline.replyDisplacement(-31, mine: true, rightToLeft: false), 31)
        XCTAssertEqual(PulseSoftTimeline.replyDisplacement(-31, mine: false, rightToLeft: true), 31)
        XCTAssertEqual(PulseSoftTimeline.replyDisplacement(31, mine: true, rightToLeft: true), 31)
        XCTAssertLessThan(PulseSoftTimeline.replyDisplacement(-31, mine: true, rightToLeft: true), 0)
    }

    func testDirectionalCornersAndQueuePrecedence() {
        let outgoingMid = PulseSoftTimeline.radius(16, mine: true, head: false, tail: false)
        let incomingTail = PulseSoftTimeline.radius(16, mine: false, head: false, tail: true)
        XCTAssertGreaterThan(outgoingMid.tl, outgoingMid.tr)
        XCTAssertEqual(outgoingMid.tr, outgoingMid.br)
        XCTAssertGreaterThan(incomingTail.bl, incomingTail.tl)
        XCTAssertEqual(PulseSoftTimeline.Delivery(pending: true, confirmedRead: true), .queued)
        XCTAssertEqual(PulseSoftTimeline.Delivery(pending: false, confirmedRead: false), .sent)
        XCTAssertEqual(PulseSoftTimeline.Delivery(pending: false, confirmedRead: true), .read)
    }
}
