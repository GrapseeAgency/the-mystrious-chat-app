import Foundation
import XCTest
@testable import Pulse

final class StoryListVisitTests:XCTestCase {
    func testExplicitSecondAuthorNeverSubstitutesFirstOrRetiredAccount() {
        let epoch=UUID(),visit=StoryListVisit(author:"maya",epoch:epoch)
        XCTAssertTrue(visit.acceptsInitialRoster(["elias","maya"],epoch:epoch))
        XCTAssertFalse(visit.acceptsInitialRoster(["elias"],epoch:epoch))
        XCTAssertFalse(visit.acceptsInitialRoster([],epoch:epoch))
        XCTAssertFalse(visit.acceptsInitialRoster(["maya"],epoch:UUID()))
        XCTAssertFalse(StoryListVisit(author:"",epoch:epoch).acceptsInitialRoster([""],epoch:epoch))
    }
}
