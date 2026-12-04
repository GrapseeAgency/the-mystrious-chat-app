import Foundation
import XCTest
@testable import Pulse

final class GlobalChatReceiptTests: XCTestCase {
    private let content = String(repeating: "🪶", count: 1000)

    private func message(_ text: String) throws -> [String: String] {
        ["id": "a0000000-0000-4000-8000-000000000001", "authorId": "owner", "name": "Member",
         "content": text, "createdAt": "2026-12-04T10:00:00Z"]
    }

    func testGlobalTextMatchesServerCodePointsAndTrim() throws {
        let msg = try JSONDecoder().decode(AnuxeveGlobalMessage.self, from: JSONSerialization.data(withJSONObject: message(content)))
        XCTAssertTrue(msg.valid)
        XCTAssertEqual(AnuxeveGlobalText.count(content), 1000)
        XCTAssertEqual(AnuxeveGlobalText.clip(content + "🧪"), content)
        XCTAssertEqual(AnuxeveGlobalText.trimmed("\u{0085}" + content + "\u{3000}"), content)
        let overflow = try JSONDecoder().decode(AnuxeveGlobalMessage.self, from: JSONSerialization.data(withJSONObject: message(content + "a")))
        XCTAssertFalse(overflow.valid)
    }

    func testGlobalPageRejectsVisibleMessagesForSuspendedViewer() throws {
        let page: [String: Any] = ["viewerId": "owner", "joined": true, "suspended": true, "rulesVersion": "global-v1",
                                  "messages": [try message(content)]]
        let value = try JSONDecoder().decode(AnuxeveGlobalPage.self, from: JSONSerialization.data(withJSONObject: page))
        XCTAssertFalse(value.confirmed(owner: "owner"))
    }
}
