import XCTest
@testable import Pulse

@MainActor
final class WhisperlinePresentationTests: XCTestCase {
    private func note(_ overrides: [String: Any] = [:]) throws -> WireChatMessage {
        var fields: [String: Any] = ["id": "note", "conversationId": "room", "senderId": "author", "kind": "text",
            "createdAt": "2026-12-09T00:00:00Z", "content": "private note", "payload": #"{"effect":"whisperline"}"#]
        for (key, value) in overrides { fields[key] = value }
        return try JSONDecoder().decode(WireChatMessage.self, from: JSONSerialization.data(withJSONObject: fields))
    }

    func testExactRoomAndEligibilityRequired() throws {
        let now = Date(timeIntervalSince1970: 40)
        let message = try note()
        XCTAssertTrue(message.mayPresentWhisperline(inPrivateConversation: "room", now: now))
        XCTAssertFalse(message.mayPresentWhisperline(inPrivateConversation: nil, now: now))
        XCTAssertFalse(message.mayPresentWhisperline(inPrivateConversation: "elsewhere", now: now))
        let variants: [[String: Any]] = [["id": "local_1"], ["senderId": "mask_123"], ["anon": true],
            ["viewOnce": true], ["expiresAt": "1970-01-01T00:00:40Z"], ["expiresAt": "unknown"],
            ["deletedAt": "2026-12-09T00:00:01Z"], ["payload": #"{"effect":"whisperline","extra":1}"#]]
        for variant in variants {
            let row = try note(variant)
            XCTAssertEqual(WireChatMessage.interactionPreview(kind: row.kind, payload: row.payload), "Whisperline")
            XCTAssertFalse(row.mayPresentWhisperline(inPrivateConversation: "room", now: now))
        }
    }
}
