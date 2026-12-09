import XCTest
@testable import Pulse

final class StarMapLayoutTests: XCTestCase {
    private let chain = [StarlinkEdge(lowId: "a", highId: "b"), StarlinkEdge(lowId: "b", highId: "root")]

    func testTraceFollowsConnectionsRatherThanLexicalOrResponseOrder() {
        let ids = ["root", "a", "b", "candidate"]
        let chart = StarMapLayout.place(root: "root", ids: ids, edges: chain)
        XCTAssertEqual(chart.points["root"], StarMapLayout.Point(0, 0))
        XCTAssertEqual(chart.strokes, [.init(from: "root", to: "b"), .init(from: "b", to: "a")])
        XCTAssertEqual(chart, StarMapLayout.place(root: "root", ids: Array(ids.reversed()), edges: Array(chain.reversed())))
    }

    func testUnlinkedCandidatesDoNotShiftTheReachableBranchOrAcquireAStroke() {
        let ids = ["a", "b", "root"]
        let current = StarMapLayout.place(root: "root", ids: ids, edges: chain)
        let nextPage = StarMapLayout.place(root: "root", ids: ids + ["older", "new"], edges: chain)
        XCTAssertEqual(current.points, nextPage.points.filter { ids.contains($0.key) })
        XCTAssertEqual(current.strokes, nextPage.strokes)
    }

    func testInvisibleOrRemovedEndpointsNeverMakeItOntoTheMap() {
        let chart = StarMapLayout.place(root: "root", ids: ["root", "b"], edges: chain + [.init(lowId: "b", highId: "b")])
        XCTAssertEqual(Set(chart.points.keys), Set(["root", "b"]))
        XCTAssertEqual(chart.strokes, [.init(from: "root", to: "b")])
        XCTAssertTrue(StarMapLayout.place(root: "root", ids: ["root", "b"], edges: []).strokes.isEmpty)
    }

    func testFullPageHasDistinctBoundedSeatsAndInvalidPagesFailClosed() {
        let ids = (0..<24).map { "story-\($0)" }
        let edges = zip(ids, ids.dropFirst()).map { StarlinkEdge(lowId: $0.0, highId: $0.1) }
        let chart = StarMapLayout.place(root: ids[0], ids: ids, edges: edges)
        XCTAssertEqual(Set(chart.points.values).count, 24)
        XCTAssertEqual(chart.strokes.count, 23)
        XCTAssertTrue(chart.points.values.allSatisfy { (-1000...1000).contains($0.x) && (-1000...1000).contains($0.y) })
        XCTAssertTrue(StarMapLayout.place(root: "missing", ids: ids, edges: []).points.isEmpty)
        XCTAssertTrue(StarMapLayout.place(root: ids[0], ids: [ids[0], ids[0]], edges: []).points.isEmpty)
        XCTAssertTrue(StarMapLayout.place(root: ids[0], ids: ids + ["extra"], edges: []).points.isEmpty)
        XCTAssertTrue(StarMapLayout.place(root: ids[0], ids: ids,
            edges: Array(repeating: StarlinkEdge(lowId: ids[0], highId: ids[1]), count: 37)).points.isEmpty)
    }
}
