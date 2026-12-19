import XCTest
@testable import Pulse

final class NativeRoomPhotoStackTests: XCTestCase {
    private func photo(_ id: String, changes: [String: Any] = [:]) throws -> WireChatMessage {
        let values: [String: Any] = [
            "id": id, "conversationId": "chat", "senderId": "peer", "kind": "image", "content": "",
            "createdAt": "2026-12-01T13:22:01Z", "imagePath": "/api/uploads/\(id).jpg",
        ]
        let json = values.merging(changes) { _, new in new }
        return try JSONDecoder().decode(WireChatMessage.self, from: JSONSerialization.data(withJSONObject: json))
    }

    func testFourPhotosFormOneStackAndKeepAllMessageIDsForExpansion() throws {
        let photos = try (0..<4).map { try photo("photo\($0)") }
        let stacks = roomPhotoStacks(photos, excluded: [], unreadRow: nil, replyCount: { _ in 0 })
        for image in photos {
            XCTAssertEqual(stacks[image.id]?.map(\.id), photos.map(\.id))
        }
    }

    func testPrivateAndIndividuallyAddressablePhotosAreNeverStacked() throws {
        let expected = ["one", "two"]
        let blocked = [
            try photo("once", changes: ["viewOnce": true]),
            try photo("deleted", changes: ["deletedAt": "2026-12-01T14:00:00Z"]),
            try photo("timed", changes: ["expiresAt": "2026-12-02T13:22:01Z"]),
            try photo("anonymous", changes: ["anon": true]),
            try photo("captioned", changes: ["content": "Not an unadorned photo"]),
            try photo("thread-reply", changes: ["parentId": "another-row"]),
            try photo("local_pending"),
        ]
        for image in blocked {
            let rows = [try photo("before"), image, try photo("one"), try photo("two")]
            let stacks = roomPhotoStacks(rows, excluded: [], unreadRow: nil, replyCount: { _ in 0 })
            XCTAssertNil(stacks["before"], image.id)
            XCTAssertNil(stacks[image.id], image.id)
            XCTAssertEqual(stacks["one"]?.map(\.id), expected)
        }
    }

    func testUnreadAndJumpBoundariesRemainAddressable() throws {
        let rows = try (0..<5).map { try photo("row\($0)") }
        let stacks = roomPhotoStacks(rows, excluded: ["row3"], unreadRow: 2) { _ in 0 }
        XCTAssertEqual(stacks["row0"]?.map(\.id), ["row0", "row1"])
        XCTAssertNil(stacks["row2"])
        XCTAssertNil(stacks["row3"])
        XCTAssertNil(stacks["row4"])
    }

    func testMiddleJumpDoesNotLeavePartialStacksAndCanRefoldAfterJump() throws {
        let rows = try (0..<7).map { try photo("photo\($0)") }
        XCTAssertTrue(roomPhotoStacks(rows, excluded: ["photo3"], unreadRow: nil) { _ in 0 }.isEmpty)
        let stacks = roomPhotoStacks(rows, excluded: [], unreadRow: nil) { _ in 0 }
        let jump = RoomPhotoStackPlan(stacks: stacks, expanded: [], targets: ["photo3"])
        XCTAssertTrue(jump.folded.isEmpty && jump.openHeads.isEmpty)
        let open = RoomPhotoStackPlan(stacks: stacks, expanded: ["photo3"], targets: [])
        XCTAssertTrue(open.folded.isEmpty); XCTAssertEqual(open.openHeads["photo0"]?.count, 7)
        let closed = RoomPhotoStackPlan(stacks: stacks, expanded: [], targets: [])
        XCTAssertEqual(closed.folded["photo3"]?.count, 7); XCTAssertTrue(closed.openHeads.isEmpty)
    }

    func testUnrelatedRowsAndRepliesNeverMerge() throws {
        let differentRoom = try photo("foreign", changes: ["conversationId": "other"])
        let differentSender = try photo("different", changes: ["senderId": "another"])
        let late = try photo("late", changes: ["createdAt": "2026-12-01T13:24:00Z"])
        let rows = [try photo("one"), differentRoom, try photo("two"), differentSender,
                    try photo("answer"), late]
        let stacks = roomPhotoStacks(rows, excluded: [], unreadRow: nil) { $0.id == "answer" ? 1 : 0 }
        XCTAssertTrue(stacks.isEmpty)
    }

    func testSharedGroupCountUsesOnlyVisibleMembershipAndExcludesChannels() throws {
        func room(_ id: String, members: [String], group: Bool = true, channel: Bool = false) throws -> WireConversationSummary {
            let json: [String: Any] = [
                "id": id, "isGroup": group, "broadcastMode": channel,
                "members": members.map { ["id": $0, "name": $0] }
            ]
            return try JSONDecoder().decode(WireConversationSummary.self, from: JSONSerialization.data(withJSONObject: json))
        }
        let both = try room("shared", members: ["me", "peer"])
        let inbox = [both, both, try room("only-me", members: ["me"]), try room("only-them", members: ["peer"]),
            try room("channel", members: ["me", "peer"], channel: true),
            try room("dm", members: ["me", "peer"], group: false)]
        XCTAssertEqual(roomInfoSharedGroupCount(inbox: inbox, viewer: "me", partner: "peer"), 1)
        XCTAssertNil(roomInfoSharedGroupCount(inbox: inbox, viewer: "me", partner: "me"))
    }
}
