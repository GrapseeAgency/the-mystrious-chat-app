import XCTest
@testable import Pulse

final class InboxSearchPresentationTests: XCTestCase {
    private func phase(_ live: String, requested: String, searching: Bool = false, error: String? = nil,
                       hits: Int? = nil, older: Bool = false, newer: Bool = false) -> InboxMessageSearchPresentation {
        .init(live: live, requested: requested, isSearching: searching, error: error,
              visibleCount: hits, hasOlder: older, hasNewer: newer)
    }

    func testBlankAndShortTermsNeverClaimNoMessageMatches() {
        XCTAssertEqual(phase("   ", requested: "old", hits: 0), .idle)
        XCTAssertEqual(phase("a", requested: "old", hits: 0), .shortQuery)
    }

    func testDebouncedAndUnavailablePagesCannotBeMistakenForEmpty() {
        XCTAssertEqual(phase("new", requested: "old", searching: true, hits: 0), .searching)
        XCTAssertEqual(phase("new", requested: "old", hits: 0), .unavailable)
        XCTAssertEqual(phase("new", requested: "new"), .unavailable)
        XCTAssertEqual(phase("new", requested: "new", error: "Unavailable", hits: 0), .failure("Unavailable"))
    }

    func testCurrentEmptyPageDistinguishesLastPageFromEmptyHistory() {
        XCTAssertEqual(phase(" new ", requested: "new", hits: 0, newer: true), .empty(hasPage: true))
        XCTAssertEqual(phase("new", requested: "new", hits: 0), .empty(hasPage: false))
        XCTAssertEqual(phase("new", requested: "new", hits: 2), .matches)
    }

    func testExcerptBoundsOnUnicodeAndLongHits() {
        let text = "😀 İSTANBUL " + String(repeating: "ধ", count: 80) + " Match " + String(repeating: "x", count: 80)
        let excerpt = InboxSearchExcerpt(content: text, query: "match")
        XCTAssertEqual(excerpt.match, "Match")
        XCTAssertTrue(excerpt.before.hasPrefix("…"))
        XCTAssertTrue(excerpt.after.hasSuffix("…"))
        XCTAssertLessThanOrEqual(excerpt.readingText.count, 90)
        let long = String(repeating: "é", count: 140)
        XCTAssertLessThanOrEqual(InboxSearchExcerpt(content: long, query: long).match.count, 88)
        XCTAssertTrue(InboxSearchExcerpt(content: long, query: "else").readingText.hasSuffix("…"))
    }
}
