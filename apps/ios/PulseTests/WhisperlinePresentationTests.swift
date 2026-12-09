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
    func testNoncanonicalOrUnconfirmedInteractionsCannotOpenAndOpaqueFallbackIsCovered() throws {
        let now = Date(timeIntervalSince1970: 40)
        for kind in ["magic", "explosive", PulseEmojiBurstStyle.wire, "whisperline"] {
            let valid = "{\"effect\":\"\(kind)\"}"
            XCTAssertNil(try note(["payload": valid]).unavailableInteraction(now: now))
            let variants: [[String: Any]] = [["id": "local_1"], ["senderId": "mask_retired"], ["anon": true],
                ["viewOnce": true], ["expiresAt": "1970-01-01T00:00:40Z"], ["deletedAt": "2026-12-09T00:00:01Z"],
                ["filePath": "/file"], ["payload": "{\"effect\":\"\(kind)\",\"extra\":1}"]]
            for variant in variants {
                let fields = ["payload": valid as Any].merging(variant, uniquingKeysWith: { _, new in new })
                XCTAssertNotNil(try note(fields).unavailableInteraction(now: now))
            }
        }
        for opaque in [#"{"effect":4}"#, "{", String(repeating: " ", count: 2050)] {
            XCTAssertEqual(try note(["payload": opaque]).unavailableInteraction(now: now), "Message details unavailable")
            XCTAssertEqual(WireChatMessage.interactionPreview(kind: "text", payload: opaque), "Message details unavailable")
        }
    }
}
