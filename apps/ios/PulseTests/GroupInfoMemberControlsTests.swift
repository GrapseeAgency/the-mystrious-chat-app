import XCTest
@testable import Pulse

final class GroupInfoMemberControlsTests: XCTestCase {
    func testSignedAdminGetsIndependentMemberRemovalAndRoleReview() {
        func actions(_ role: String) -> GroupInfoMemberControls.Availability {
            GroupInfoMemberControls.availability(viewer: "owner", viewerIsAdmin: true,
                member: "other", role: role, requiresVerifiedRole: true, canReview: true)
        }
        XCTAssertEqual(actions("member"), .init(role: .promote, remove: true))
        XCTAssertEqual(actions("admin"), .init(role: .demote, remove: false))
    }

    func testReadOnlyIdentityDoesNotAdvertiseDisabledOrNestedActions() {
        let unavailable = GroupInfoMemberControls.Availability()
        XCTAssertEqual(GroupInfoMemberControls.availability(viewer: "owner", viewerIsAdmin: true,
            member: "owner", role: "admin", requiresVerifiedRole: true, canReview: true), unavailable)
        XCTAssertEqual(GroupInfoMemberControls.availability(viewer: "viewer", viewerIsAdmin: false,
            member: "other", role: "member", requiresVerifiedRole: true, canReview: true), unavailable)
        XCTAssertEqual(GroupInfoMemberControls.availability(viewer: "owner", viewerIsAdmin: true,
            member: "other", role: "member", requiresVerifiedRole: true, canReview: false), unavailable)
        XCTAssertEqual(GroupInfoMemberControls.availability(viewer: "owner", viewerIsAdmin: true,
            member: "other", role: nil, requiresVerifiedRole: true, canReview: true), unavailable)
    }
}
