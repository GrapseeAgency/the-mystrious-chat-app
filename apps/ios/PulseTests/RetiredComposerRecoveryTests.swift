import Foundation
import XCTest
@testable import Pulse

final class RetiredComposerRecoveryTests: XCTestCase {
    func testRetirementDropsQueuedSchedulesWithoutTouchingOtherRooms() throws {
        let owner = "owner"
        let store = try PulseStore(owner: owner)
        let old = PulseScheduledCommand(owner:owner,clientId:"original",kind:"create",conversationId:"retired-room",
            text:"must not return",scheduledAt:"2026-12-04T18:00:00Z")
        let other = PulseScheduledCommand(owner:owner,clientId:"unrelated",kind:"create",conversationId:"active-room",
            text:"keep intact",scheduledAt:"2026-12-04T18:00:00Z")
        try store.stageScheduledCommand(old)
        try store.stageScheduledCommand(other)
        try store.retireDm(AnuxeveDmDeletion(viewerId:owner,conversationId:"retired-room",state:"deleted",
            updatedAt:nil,metadataRev:nil,eligible:nil,reason:nil,deletedAt:"2026-12-04T16:00:00Z"))

        XCTAssertThrowsError(try store.stageScheduledCommand(old))
        try store.finishScheduledCommand(old,result:"ignored late response")
        XCTAssertNil(try store.scheduledCommandResult(old))
        XCTAssertEqual(try store.scheduledCommandPage(owner:owner).map(\.clientId), ["unrelated"])
        XCTAssertFalse(try store.composerRecoveryPage(owner:owner).items.contains { $0.conversationId == "retired-room" })
    }

    func testRetirementSuppressesLateRecoveryWithoutDeletingUnrelatedDrafts() throws {
        let path = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".sqlite").path
        defer {
            for suffix in ["", "-wal", "-shm", ".draft-recovery"] {
                try? FileManager.default.removeItem(atPath: path + suffix)
            }
        }
        let owner = "owner"
        let retired = "retired-room"
        let active = "active-room"
        let store = try PulseStore(path: path, composerOwner: owner)
        let files = PulseDraftCheckpointJournal(path: path)
        func json<T: Encodable>(_ item: T) throws -> String {
            String(decoding: try JSONEncoder().encode(item), as: UTF8.self)
        }
        try store.preserveDetachedDraft(text: "known retired copy", id: UUID(), room: retired, root: nil)
        try store.preserveDetachedDraft(text: "keep active copy", id: UUID(), room: active, root: nil)
        try store.retireDm(AnuxeveDmDeletion(viewerId:owner,conversationId:retired,state:"deleted",
            updatedAt:nil,metadataRev:nil,eligible:nil,reason:nil,deletedAt:"2026-12-04T16:00:00Z"))

        let lateEdit = "composer-local-edit:v1|owner|retired-message"
        let lateDetached = "composer-detached:v1|owner|late-copy"
        let legacy = "composer-local-edit:v1|owner|unmapped-legacy-message"
        _ = try files.write(lateEdit, text: json(PulseComposerLocalEdit(text:"late edit",baseText:"original",
            baseEditedAt:nil,conversationId:retired)))
        _ = try files.write(lateDetached, text: json(PulseDetachedDraft(conversationId:retired,rootId:nil,text:"late draft")))
        _ = try files.write(legacy, text: json(PulseComposerLocalEdit(text:"unmapped edit",baseText:"original",baseEditedAt:nil)))
        _ = try files.write(retired, text:"late plain draft")

        let reopened = try PulseStore(path: path, composerOwner: owner)
        let recovery = try reopened.composerRecoveryPage(owner: owner)
        XCTAssertEqual(recovery.items.map(\.text), ["keep active copy"])
        XCTAssertNil(try reopened.recoveredComposerEdit(owner:owner,id:"retired-message",room:retired))
        XCTAssertNil(reopened.draftSnapshot(conversationId:retired))
        XCTAssertNil(try files.read(lateEdit))
        XCTAssertNil(try files.read(lateDetached))
        XCTAssertNil(try files.read(retired))
        XCTAssertNotNil(try files.read(legacy), "Unmapped old bytes are withheld, not attributed to the wrong chat")
        XCTAssertThrowsError(try reopened.preserveDetachedDraft(text:"must fail",id:UUID(),room:retired,root:nil))
    }
}
