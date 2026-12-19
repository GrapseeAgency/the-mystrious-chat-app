import XCTest
@testable import Pulse

final class UpdateThreadPlanTests:XCTestCase {
    func testOrdinaryPostNeverInventsThread(){var p=UpdateThreadPlan();XCTAssertEqual(p.confirmed("post"),.finished(nil))}
    func testNoRootFromStatusAlone(){
        var p=UpdateThreadPlan();p.add();p.waiting[0].text="keep"
        XCTAssertEqual(p.confirmed(nil),.needsRoot);XCTAssertEqual(p.confirmed(""),.needsRoot)
        XCTAssertEqual(p.waiting.first?.text,"keep")
    }
    func testImmutableRootAndExplicitParts(){
        var p=UpdateThreadPlan();p.add();p.add();p.waiting[0].text="two";p.waiting[1].text="three"
        XCTAssertEqual(p.confirmed("server-post"),.next("two"));XCTAssertEqual(p.current,2);XCTAssertEqual(p.total,3)
        XCTAssertEqual(p.confirmed("reply"),.next("three"));XCTAssertEqual(p.root,"server-post")
        XCTAssertEqual(p.confirmed(nil),.finished("server-post"))
    }
    func testBoundsAndUnicode(){
        var p=UpdateThreadPlan();p.add();XCTAssertFalse(p.valid)
        for text in [" \n ","x\0",String(repeating:"x",count:5001)] {p.waiting[0].text=text;XCTAssertFalse(p.valid)}
        p.waiting[0].text=String(repeating:"😀",count:5000);XCTAssertTrue(p.valid)
        for _ in 0..<18 {p.add()};XCTAssertEqual(p.total,8)
        _=p.confirmed("real");XCTAssertFalse(p.canAppend);XCTAssertEqual(p.total,8)
    }
    func testEmojiPublicationLimitCountsScalarsWithoutTruncation(){
        XCTAssertEqual(appendUpdateEmoji("Hi","👩🏽‍💻"),"Hi👩🏽‍💻")
        XCTAssertNotNil(appendUpdateEmoji(String(repeating:"😀",count:4998),"❤️"))
        XCTAssertNil(appendUpdateEmoji(String(repeating:"😀",count:4999),"❤️"))
        XCTAssertNil(appendUpdateEmoji("kept",""));XCTAssertNil(appendUpdateEmoji("kept","\0"))
    }
}
