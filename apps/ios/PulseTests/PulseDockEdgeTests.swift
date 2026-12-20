import XCTest
@testable import Pulse

final class PulseDockEdgeTests: XCTestCase {
    func testRowSwipesAndTapsAreNotTabGestures() {
        XCTAssertNil(PulseDockEdge.next(from: .tab(.chats), width: 393, startX: 196.5, dx: -120, dy: 0, rtl: false))
        XCTAssertNil(PulseDockEdge.next(from: .tab(.chats), width: 393, startX: 377, dx: -100, dy: 0, rtl: false))
        XCTAssertNil(PulseDockEdge.next(from: .tab(.chats), width: 393, startX: 196.5, dx: 0, dy: 0, rtl: false))
        XCTAssertNil(PulseDockEdge.next(from: .tab(.chats), width: 393, startX: 392, dx: -120, dy: 60, rtl: false))
    }

    func testEdgesUseDockOrderAndLayoutDirectionWithoutWrapping() {
        XCTAssertEqual(PulseDockEdge.order, [.tab(.chats), .tab(.calls), .updates, .tab(.contacts), .tab(.profile)])
        XCTAssertEqual(PulseDockEdge.next(from: .tab(.calls), width: 393, startX: 392, dx: -85, dy: 3, rtl: false), .updates)
        XCTAssertEqual(PulseDockEdge.next(from: .tab(.contacts), width: 393, startX: 2, dx: 85, dy: 3, rtl: false), .updates)
        XCTAssertEqual(PulseDockEdge.next(from: .tab(.calls), width: 375, startX: 2, dx: 85, dy: 3, rtl: true), .updates)
        XCTAssertNil(PulseDockEdge.next(from: .tab(.chats), width: 393, startX: 0, dx: 85, dy: 0, rtl: false))
        XCTAssertNil(PulseDockEdge.next(from: .tab(.hub), width: 393, startX: 392, dx: -85, dy: 0, rtl: false))
    }
}
