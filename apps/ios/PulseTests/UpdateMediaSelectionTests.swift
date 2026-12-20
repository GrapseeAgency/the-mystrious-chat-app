import XCTest
@testable import Pulse

final class UpdateMediaSelectionTests:XCTestCase{
    func testScopeAndCapacityAreRecheckedOnReturnFromPhotosOrFiles(){
        let epoch=UUID(),r=UpdateMediaPickReview(epoch:epoch,draft:"d",slots:4)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"d",available:4,count:4,editable:true),.accept)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"d",available:8,count:5,editable:true),.overflow)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"d",available:1,count:2,editable:true),.overflow)
        XCTAssertEqual(r.decide(epoch:UUID(),editor:"d",available:4,count:1,editable:true),.ignore)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"next",available:4,count:1,editable:true),.ignore)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"d",available:4,count:1,editable:false),.ignore)
        XCTAssertEqual(r.decide(epoch:epoch,editor:"d",available:4,count:0,editable:true),.ignore)
    }

    func testQueuedItemIsRecheckedBeforeReadUploadAndAttachment() {
        let owner=UUID(),review=UpdateMediaPickReview(epoch:owner,draft:"draft",slots:4)
        func stage(_ epoch:UUID,_ key:String="draft",_ active:Bool=true,_ ready:Bool=true,
                   _ pending:Bool=false,_ editable:Bool=true,_ capacity:Int=4)->UpdateMediaPickReview.Stage {
            review.stage(epoch:epoch,editor:key,foreground:active,journalReady:ready,pending:pending,editable:editable,available:capacity,remaining:2)
        }
        XCTAssertEqual(stage(owner),.ready);XCTAssertEqual(stage(owner,"draft",false),.wait)
        XCTAssertEqual(stage(owner,"draft",true,false),.wait);XCTAssertEqual(stage(UUID()),.discard)
        XCTAssertEqual(stage(owner,"next"),.discard);XCTAssertEqual(stage(owner,"draft",true,true,true),.discard)
        XCTAssertEqual(stage(owner,"draft",true,true,false,false),.discard)
        XCTAssertEqual(stage(owner,"draft",true,true,false,true,1),.discard)
    }

    @MainActor func testComposerStagingStopsAtEveryRevokedBoundary() async throws {
        for stop in 0...3 {
            var count=0, effects=[String]()
            try await stageReviewedUpdateMedia(cleared:{defer{count+=1};return count<stop},
                read:{effects.append("read");return "bytes"},
                upload:{bytes in XCTAssertEqual(bytes,"bytes");effects.append("upload");return "receipt"},
                attach:{receipt in XCTAssertEqual(receipt,"receipt");effects.append("attach")})
            XCTAssertEqual(effects,Array(["read","upload","attach"].prefix(stop)))
        }
    }
}
