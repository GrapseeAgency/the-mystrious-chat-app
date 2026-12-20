#if DEBUG && (targetEnvironment(simulator) || os(Linux))
import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
import XCTest
@testable import Pulse

final class UpdateReferencePhotoStoreTests:XCTestCase {
    private let who="reference-owner",key="1F710343-48C1-49CC-AB07-B5A062720DED"
    private let raw=Data([1,2,3]),hash=String(repeating:"a",count:64)
    // The fixture's ImageIO validation is separate. These tests cover the
    // post-validation receipt, byte transport boundary and publication scope.
    func testReplayIsExactAndAnUnknownIdCannotEnterAPublishedPost()throws {
        var s=UpdateReferencePhotoStore()
        let proof=s.accept(owner:who,key:key,mime:"image/png",bytes:raw,hash:hash)
        guard case .confirmed(let item)=proof else{return XCTFail("fixture refused known scope")}
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/png",bytes:raw,hash:hash),proof)
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/png",bytes:Data([9]),hash:hash),.refused(409))
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/jpeg",bytes:raw,hash:hash),.refused(409))
        XCTAssertEqual(s.find(owner:who,id:item.id)?.bytes,raw);XCTAssertNil(s.find(owner:"other",id:item.id))
        let field=["id":item.id,"description":"Three-color sample"]
        XCTAssertNil(s.publishable(owner:"other",fields:[field]))
        XCTAssertNil(s.publishable(owner:who,fields:[field,field]))
        XCTAssertNil(s.publishable(owner:who,fields:[["id":"unknown","description":""]]))
        let row=try XCTUnwrap(s.publishable(owner:who,fields:[field])?.first)
        XCTAssertEqual(row["description"] as? String,"Three-color sample");XCTAssertEqual(row["id"] as? String,item.id)
        XCTAssertEqual(row["mime"] as? String,"image/png");XCTAssertEqual(row["hasPoster"] as? Bool,false)
    }
    func testInvalidScopeAndResourceBudgetDoNotIssueReceipts() {
        var s=UpdateReferencePhotoStore()
        XCTAssertEqual(s.accept(owner:"other",key:key,mime:"image/png",bytes:raw,hash:hash),.refused(422))
        XCTAssertEqual(s.accept(owner:who,key:"not-a-key",mime:"image/png",bytes:raw,hash:hash),.refused(422))
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"text/plain",bytes:raw,hash:hash),.refused(422))
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/png",bytes:raw,hash:""),.refused(422))
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/png",bytes:Data(count:256*1024+1),hash:hash),.refused(422))
        for _ in 0..<4 {guard case .confirmed=s.accept(owner:who,key:UUID().uuidString,mime:"image/png",bytes:raw,hash:hash) else{return XCTFail()}}
        XCTAssertEqual(s.accept(owner:who,key:key,mime:"image/png",bytes:raw,hash:hash),.refused(409))
    }
    func testBoundedBodyAndStreamReadDoNotTruncateAtTheLimit() {
        var request=URLRequest(url:URL(fileURLWithPath:"/synthetic"))
        for count in [0,1,4095,4096,4097,8192,8193] {
            let bytes=Data(repeating:3,count:count),expected=count<=8192 ? bytes:nil
            request.httpBody=bytes
            XCTAssertEqual(UpdateReferencePhotoStore.bytes(request,limit:8192),expected)
            request.httpBodyStream=InputStream(data:bytes)
            XCTAssertEqual(UpdateReferencePhotoStore.bytes(request,limit:8192),expected)
        }
    }
}
#endif
