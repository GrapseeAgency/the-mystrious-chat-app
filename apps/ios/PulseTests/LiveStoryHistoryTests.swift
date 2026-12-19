import XCTest
@testable import Pulse

final class LiveStoryHistoryTests: XCTestCase {
    private let now=Date(timeIntervalSince1970:100)
    private func item(_ id:String,_ seen:Bool=false,_ created:Int=50,_ end:Int=120)->[String:Any] {
        let format=ISO8601DateFormatter()
        func at(_ value:Int)->String{format.string(from:Date(timeIntervalSince1970:TimeInterval(value)))}
        return ["id":id,"viewedByMe":seen,"caption":" synthetic ","createdAt":at(created),"expiresAt":at(end)]
    }
    private func group(_ id:String,_ mine:Bool,_ stories:[[String:Any]])throws->WireStoryGroup {
        let json:[String:Any]=["user":["id":id,"name":id],"mine":mine,"allSeen":true,"stories":stories]
        return try JSONDecoder().decode(WireStoryGroup.self,from:JSONSerialization.data(withJSONObject:json))
    }
    func testViewedRequiresActualItemReceiptAndExcludesMine()throws{
        let feed=try [group("alice",false,[item("unseen"),item("seen",true)]),group("me",true,[item("own",true)])]
        let rows=StoryHistoryEntry.project(feed,viewer:"me",lane:.viewed,now:now)
        XCTAssertEqual(rows.map(\.id),["seen"]);XCTAssertEqual(rows.first?.caption,"synthetic")
    }
    func testOwnerMustMatchAndExpiredRowsDisappear()throws{
        let feed=try [group("me",true,[item("own"),item("ends",false,50,100),item("invalid",false,130,110)]),
                      group("other",true,[item("wrong")]),group("me",false,[item("also-wrong",true)])]
        XCTAssertEqual(StoryHistoryEntry.project(feed,viewer:"me",lane:.yours,now:now).map(\.id),["own"])
        XCTAssertTrue(StoryHistoryEntry.project(feed,viewer:"",lane:.yours,now:now).isEmpty)
    }
    func testViewedOrderUsesPublishedDatesAndStableTies()throws {
        let feed=try [group("alice",false,[item("z",true,30),item("c",true,35)]),group("bruno",false,[item("b",true,35)])]
        XCTAssertEqual(StoryHistoryEntry.project(feed,viewer:"me",lane:.viewed,now:now).map(\.id),["b","c","z"])
    }
}
