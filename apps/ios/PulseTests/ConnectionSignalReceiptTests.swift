import XCTest
@testable import Pulse

final class ConnectionSignalReceiptTests: XCTestCase {
    private func receipt(rule: String = #"{"signal":"off","revision":0}"#) throws -> AnuxevePair {
        let json = """
        {"ownerId":"a","peerId":"b","state":"connected","revision":4,
         "signalKind":"flare","supportsFlare":true,"preferredSignal":"spark","autoAcceptRule":\(rule)}
        """
        return try JSONDecoder().decode(AnuxevePair.self, from: Data(json.utf8))
    }

    func testAutoAcceptRequiresExactSignalRevisionAndIdentity() throws {
        let value = try receipt()
        XCTAssertNoThrow(try value.confirm(owner: "a", peer: "b", action: "flare", prior: 3))
        XCTAssertThrowsError(try value.confirm(owner: "a", peer: "b", action: "spark", prior: 3))
        XCTAssertThrowsError(try value.confirm(owner: "a", peer: "b", action: "flare", prior: 2))
        XCTAssertThrowsError(try value.confirm(owner: "b", peer: "a", action: "flare", prior: 3))
        let legacy = try receipt(rule: "null")
        XCTAssertThrowsError(try legacy.confirm(owner: "a", peer: "b", action: "flare", prior: 3))
        let invalidRule = try receipt(rule: #"{"signal":"spark","revision":0}"#)
        XCTAssertThrowsError(try invalidRule.confirm(owner: "a", peer: "b"))
    }
}
