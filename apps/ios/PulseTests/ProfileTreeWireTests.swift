import XCTest
@testable import Pulse

final class ProfileTreeWireTests: XCTestCase {
    // Same synthetic Go projection as ProfileTreeWireTest in Android's test-only sources.
    private let organ = #"{"space":{"convention":"gltf-rh-y-up","unit":"meter","origin":"root-collar","localBasis":"shortest-arc:+Y-to-direction"},"sceneKey":"cedd15839d1135d0aaeadeb5","scopeKey":"ec369525e835dbeee44c72a0","transition":"current-grants-only-v1","version":1,"season":"spring","stems":[{"key":"9b29ed808f286573c4d37b74","site":0,"lengthQ":21,"radiusQ":3,"angleMilliTurns":6,"parentAlong":0,"localDirection":[0,1,0],"lengthM":0.0525,"baseRadiusM":0.0012000000000000001,"tipRadiusM":0.0007920000000000001},{"key":"a4c2e3cb5a5ed84c449d0d55","parent":"9b29ed808f286573c4d37b74","site":0,"lengthQ":3,"radiusQ":2,"angleMilliTurns":188,"parentAlong":1,"localDirection":[0.09005278466631654,0.9902680687415703,-0.106111488561242],"lengthM":0.0075,"baseRadiusM":0.0008,"tipRadiusM":0.000528}],"leaves":[{"key":"ba4be119ddff228bf69f841e","stem":"a4c2e3cb5a5ed84c449d0d55","side":0,"areaQ":4,"autumnPigmentQ":0,"mount":{"along":0.76,"azimuthRad":5.416105734788804}},{"key":"4bfb1775828f3ba12bb0aac2","stem":"a4c2e3cb5a5ed84c449d0d55","side":1,"areaQ":4,"autumnPigmentQ":0,"mount":{"along":0.8,"azimuthRad":2.2745130811990104}}],"flowers":[],"birds":[],"habitat":[]}"#
    private func decode(_ text: String, visitor: Bool = false) throws -> ProfileTreeFrame {
        try ProfileTreeWire.frame(Data(text.utf8),visitor: visitor)
    }
    func testAcceptsProjectorFrameAndSeparatesPermissions() throws {
        let s = try decode(organ)
        XCTAssertEqual(s.stems.count,2)
        XCTAssertEqual(s.leaves.count,2)
        XCTAssertEqual(s.leaves[0].stem,s.stems[1].key)
        XCTAssertFalse(s.sharesRenderScope(with: try decode(organ.replacingOccurrences(of:s.scopeKey,with:"000000000000000000000000"))))
        XCTAssertFalse(try decode(organ.replacingOccurrences(of:"0.76",with:"0.77")).canInterpolate(from:s))
        XCTAssertTrue(s.sharesRenderScope(with: try decode(organ.replacingOccurrences(of:"spring",with:"summer"))))
        XCTAssertThrowsError(try decode(organ,visitor:true))
    }
    func testPermitsOnlyTheCurrentlyScopedFlowerAndSingleVisitorBird() throws {
        // Synthetic wire vector, not evidence of an account or access grant.
        let flower = #"{"key":"26c26c93b723c372e1815bc8","stem":"9b29ed808f286573c4d37b74","kind":"story-flower","mount":{"along":0.648359375,"azimuthRad":5.445823544592512}}"#, bird = #"{"key":"fa6127bcc050d81b87b5010f","stem":"9b29ed808f286573c4d37b74","kind":"resident-bird","mount":{"along":0.7675,"azimuthRad":1.361791444445478}}"#
        let visitor = organ.replacingOccurrences(of:"cedd15839d1135d0aaeadeb5",with:"97d518f346448571c7995f2a")
            .replacingOccurrences(of:"ec369525e835dbeee44c72a0",with:"b4b6b8262a0162dae56f77d5")
            .replacingOccurrences(of:#""flowers":[]"#,with:#""flowers":["# + flower + "]")
            .replacingOccurrences(of:#""birds":[]"#,with:#""birds":["# + bird + "]")
        let f = try decode(visitor,visitor:true)
        XCTAssertEqual(f.flowers.first?.key,"26c26c93b723c372e1815bc8")
        XCTAssertEqual(f.flowers.first?.stem,f.stems.first?.key)
        XCTAssertFalse(f.canInterpolate(from:try decode(organ)))
        let extra = bird.replacingOccurrences(of:"fa6127bcc050d81b87b5010f",with:"00112233445566778899aabb")
        XCTAssertThrowsError(try decode(visitor.replacingOccurrences(of:bird,with:bird + "," + extra),visitor:true))
        XCTAssertThrowsError(try decode(visitor.replacingOccurrences(of:"story-flower",with:"biological-flower"),visitor:true))
        XCTAssertThrowsError(try decode(visitor.replacingOccurrences(of:"26c26c93b723c372e1815bc8",with:f.stems[0].key),visitor:true))
    }
    func testRejectsCorruptionAndUnrecognizedPayloads() {
        for (from,to) in [
            (#""version":1"#,#""version":2"#), (#""version":1"#,#""version":"1""#),
            (#""version":1"#,#""version":2,"version":1"#),
            (#""season":"spring""#,#""season":"spring","caption":"not-permitted-on-wire""#),
            (#""parent":"9b29ed808f286573c4d37b74""#,#""parent":"a4c2e3cb5a5ed84c449d0d55""#),
            (#""side":1"#,#""side":0"#), ("0.0525","0.0527"),
            (#""along":0.76"#,#""along":3"#), (#""areaQ":4"#,#""areaQ":-1"#), ("5.416105734788804","6.4")
        ] {
            let altered = organ.replacingOccurrences(of:from,with:to)
            XCTAssertNotEqual(organ,altered)
            XCTAssertThrowsError(try decode(altered))
        }
    }
    func testResidentWitnessHasOneExactPrivateShape() {
        let scene = String(repeating:"1",count:24), before = String(repeating:"2",count:24)
        let next = String(repeating:"3",count:24), event = String(repeating:"4",count:24)
        let good = #"{"treeResidentReceipt":{"version":1,"kind":"accepted","eventKey":"\#(event)","sceneKey":"\#(scene)","fromScopeKey":"\#(before)","toScopeKey":"\#(next)"}}"#
        func read(_ s:String, _ kind:String="accepted") -> String? {
            ProfileTreeWire.directResidentScope(Data(s.utf8),kind:kind,scene:scene,from:before)
        }
        XCTAssertEqual(read(good),next)
        XCTAssertEqual(read(good.replacingOccurrences(of:"accepted",with:"removed"),"removed"),next)
        for (from,to) in [("accepted","removed"),(scene,next),(before,next),(next,before),(event,"bad"),
                          (#""version":1"#,#""version":true"#),(#""version":1"#,#""version":2,"version":1"#),
                          (#""version":1"#,#""version":1,"tier":"unknown""#)] {
            XCTAssertNil(read(good.replacingOccurrences(of:from,with:to)))
        }
        XCTAssertNil(read("{}")); XCTAssertNil(read(String(repeating:" ",count:8192)+good))
        XCTAssertTrue(ProfileTreeWire.residentProofHeader("1000000000000."+event))
        XCTAssertFalse(ProfileTreeWire.residentProofHeader("010."+event))
        XCTAssertFalse(ProfileTreeWire.residentProofHeader("100."+event+",100."+event))
    }
    func testConsentRequiresARealRevisionAndStrictTypes() throws {
        let input = #"{"active":false,"revision":0,"policyVersion":1,"canEnroll":false}"#
        XCTAssertEqual(try ProfileTreeWire.consent(Data(input.utf8)).revision,0)
        for (from,to) in [("false","true"),("false",#""false""#),(#""policyVersion":1"#,#""policyVersion":2"#),(#""revision":0"#,#""revision":-1"#)] {
            XCTAssertThrowsError(try ProfileTreeWire.consent(Data(input.replacingOccurrences(of:from,with:to).utf8)))
        }
    }
}
