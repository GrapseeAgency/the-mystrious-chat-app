import XCTest
@testable import Pulse

final class SoundWordTests: XCTestCase {
    func testPlayEveryWordWithoutChangingTheText() {
        let body = "  “SEA!”  বৃষ্টি।\n🐦\twind love 🔔 dream 🫶"
        let score = SoundWordScore.score(body)
        XCTAssertEqual(score.map { String(body[$0.range]) }, ["“SEA!”", "বৃষ্টি।", "🐦", "wind", "love", "🔔", "dream", "🫶"])
        XCTAssertEqual(score.prefix(6).map(\.clip), ["sea", "rain", "bird", "wind", "heart", "bell"])
        XCTAssertTrue(score.suffix(2).allSatisfy { $0.clip.hasPrefix("note") })
        XCTAssertTrue(SoundWordScore.score(" \t\n").isEmpty)
    }

    func testOnlySingleFieldInteractiveReceipts() {
        for name in ["soundword", "emoji_pop"] {
            XCTAssertEqual(WireChatMessage.receiptBoundEffect(in: ["effect": name]), name)
            XCTAssertNil(WireChatMessage.receiptBoundEffect(in: ["effect": name,"audioPath":"https://example.invalid"]))
        }
        XCTAssertEqual(Set(PulseEmojiBurstStyle.popEmoji).count, 12)
        XCTAssertFalse(PulseEmojiBurstStyle.popEmoji.contains("❤️ plus text"))
    }
}
