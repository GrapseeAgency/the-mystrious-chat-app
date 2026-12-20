import XCTest
@testable import Pulse

final class PulseStampWireTests: XCTestCase {
    func testAdditionalMetadataDoesNotEraseOrOverrideARealPayload() {
        XCTAssertEqual(PulseStampId.fromMessage(payload: #"{"emoji":"paw","variant":"soft","pack":"Expressions"}"#, body: ""), .paw)
        XCTAssertEqual(PulseStampId.fromMessage(payload: #"{"emoji":"heart","variant":{"step":1}}"#, body: "rocket"), .heart)
        XCTAssertEqual(PulseStampId.payloadParts(#"{"emoji":"heart","pack":"Celebrate"}"#)?.pack, "Celebrate")
    }
    func testBlankOrMalformedPayloadFallsBackButUnknownExplicitIDUsesRegistryDefault() {
        XCTAssertEqual(PulseStampId.fromMessage(payload: #"{"emoji":"  "}"#, body: "🚀"), .rocket)
        XCTAssertEqual(PulseStampId.fromMessage(payload: "{broken", body: "gift"), .gift)
        XCTAssertEqual(PulseStampId.fromMessage(payload: #"{"emoji":"future-id"}"#, body: "rocket"), .sparkles)
    }
}
