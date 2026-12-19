import XCTest
@testable import Pulse

final class UpdateDetailBindingTests:XCTestCase {
    private func post(id:String="root",author:String="a",audience:String="connections",body:String="Original")throws->UpdateNote {
        let v:[String:Any]=["id":id,"kind":"post","audience":audience,"body":body,"createdAt":"2026-01-01T00:00:00Z",
            "author":["id":author,"name":"A"],"media":[],"originalUnavailable":false,"nodded":false,"saved":false]
        return try JSONDecoder().decode(UpdateNote.self,from:JSONSerialization.data(withJSONObject:v))
    }
    func testNoBindingAcrossSubjectsAudienceOrEdits()throws{
        let author=UpdateAuthor(id:"a",name:"A",username:nil,avatar:nil)
        let h=UpdateThreadHeader(id:"root",kind:"post",body:"Original",hasMore:false,audience:"connections",author:author)
        XCTAssertTrue(h.confirms(try post()))
        XCTAssertFalse(h.confirms(try post(id:"other")));XCTAssertFalse(h.confirms(try post(author:"b")))
        XCTAssertFalse(h.confirms(try post(audience:"public")));XCTAssertFalse(h.confirms(try post(body:"Edited")))
    }
    func testTruncationRequiresExactlyTheVerifiedUnicodePrefix()throws{
        let author=UpdateAuthor(id:"a",name:"A",username:nil,avatar:nil),prefix=String(repeating:"🐚",count:360)
        let h=UpdateThreadHeader(id:"root",kind:"post",body:prefix,hasMore:true,audience:"connections",author:author)
        XCTAssertTrue(h.confirms(try post(body:prefix+"tail")))
        XCTAssertFalse(h.confirms(try post(body:prefix)));XCTAssertFalse(h.confirms(try post(body:"x"+prefix)))
    }
}
