import XCTest
import UIKit
@testable import Pulse

@MainActor
final class AttachmentDeliveryTests: XCTestCase {
    func testVoiceBytesAndIdentitySurviveStoreReopen() throws {
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: directory) }
        let path = directory.appendingPathComponent("outbox.sqlite").path
        var operation: String?
        do {
            let store = try PulseStore(path: path)
            let message = try PulseAttachmentDelivery.enqueue(store: store, viewer: PulseViewer(id: "me", name: "Me"),
                conversationId: "room", content: "", dataUrl: "data:audio/mp4;base64,aGVsbG8=",
                envelope: PulseOutboxForward(kind: "audio", durationMs: 2300, fileName: "recording.m4a", fileSize: 5, topicId: "original-topic", anon: true))
            XCTAssertEqual(PulseAttachmentDelivery.pendingLabel(message), "Voice note queued")
            XCTAssertNil(message.fileSize)
            XCTAssertNil(message.fileName)
            operation = try store.outboxPending().first?.clientId
        }
        let store = try PulseStore(path: path)
        let row = try XCTUnwrap(store.outboxPending().first)
        let envelope = try XCTUnwrap(PulseOutboxForward.decode(row.payloadJson))
        XCTAssertEqual(row.clientId, operation)
        XCTAssertEqual(envelope.uploadDataUrl, "data:audio/mp4;base64,aGVsbG8=")
        XCTAssertEqual(envelope.durationMs, 2300)
        XCTAssertEqual(envelope.topicId, "original-topic")
        XCTAssertEqual(envelope.anon, true)
        XCTAssertNil(envelope.fileSize)
    }

    func testInvalidUploadsDoNotConsumeLocalQueueSpace() throws {
        let store = try PulseStore()
        let viewer = PulseViewer(id: "me", name: "Me")
        for url in ["data:application/octet-stream;base64,aGVsbG8=", "data:image/jpeg;base64,", "invalid"] {
            XCTAssertThrowsError(try PulseAttachmentDelivery.enqueue(store: store, viewer: viewer,
                conversationId: "room", content: "", dataUrl: url, envelope: PulseOutboxForward(kind: "image")))
        }
        XCTAssertThrowsError(try PulseAttachmentDelivery.enqueue(store: store, viewer: viewer,
            conversationId: "room", content: "", dataUrl: "data:audio/mp4;base64,aGVsbG8=",
            envelope: PulseOutboxForward(kind: "audio", durationMs: 600_100)))
        XCTAssertEqual(try store.countOutbox(), 0)
    }

    private func smallJPEG() -> Data {
        UIGraphicsImageRenderer(size: CGSize(width: 2, height: 2)).jpegData(withCompressionQuality: 0.8) { renderer in
            UIColor.white.setFill()
            renderer.fill(CGRect(x: 0, y: 0, width: 2, height: 2))
        }
    }

    func testPhotoBatchQueuesOrdinaryPhotosWithoutConsumingExistingText() throws {
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: directory) }
        let path = directory.appendingPathComponent("batch.sqlite").path
        let viewer = PulseViewer(id: "me", name: "Me")
        let bytes = smallJPEG()
        let ids: Set<String>
        do {
            let store = try PulseStore(path: path, composerOwner: viewer.id)
            try store.saveDraft(conversationId: "room", text: "Keep this")
            let rows = try PulseAttachmentDelivery.enqueueReviewedPhotos(store: store, viewer: viewer,
                conversationId: "room", topicId: "topic", jpegPhotos: [bytes, bytes, bytes, bytes])
            ids = Set(rows.map(\.id))
            XCTAssertEqual(ids.count, 4)
        }
        let recovered = try PulseStore(path: path, composerOwner: viewer.id)
        let queue = try recovered.outboxPending()
        XCTAssertEqual(Set(queue.map { "local_" + $0.clientId }), ids)
        try queue.forEach { row in
            let envelope = try XCTUnwrap(PulseOutboxForward.decode(row.payloadJson))
            XCTAssertEqual(row.conversationId, "room")
            XCTAssertEqual(row.kind, "image")
            XCTAssertEqual(row.content, "")
            XCTAssertEqual(envelope.topicId, "topic")
            XCTAssertEqual(envelope.uploadDataUrl, "data:image/jpeg;base64," + bytes.base64EncodedString())
            XCTAssertNotEqual(envelope.viewOnce, true)
        }
        XCTAssertEqual(recovered.draft(conversationId: "room"), "Keep this")
    }

    func testInvalidOrWrongAccountBatchQueuesNothing() throws {
        let store = try PulseStore(owner: "me")
        let viewer = PulseViewer(id: "me", name: "Me")
        let stranger = PulseViewer(id: "stranger", name: "Stranger")
        let bytes = smallJPEG()
        XCTAssertThrowsError(try PulseAttachmentDelivery.enqueueReviewedPhotos(store: store, viewer: viewer,
            conversationId: "room", topicId: nil, jpegPhotos: [bytes, Data()]))
        XCTAssertThrowsError(try PulseAttachmentDelivery.enqueueReviewedPhotos(store: store, viewer: viewer,
            conversationId: "room", topicId: nil, jpegPhotos: Array(repeating: bytes, count: 7)))
        XCTAssertThrowsError(try PulseAttachmentDelivery.enqueueReviewedPhotos(store: store, viewer: stranger,
            conversationId: "room", topicId: nil, jpegPhotos: [bytes, bytes]))
        XCTAssertEqual(try store.countOutbox(), 0)
    }

    func testSecondInsertFailureRollsBackFirstPhotoAndOptimisticRows() throws {
        let store = try PulseStore(owner: "me")
        let viewer = PulseViewer(id: "me", name: "Me")
        let alreadyQueued = "existing-operation"
        let existing = TempMessages.make(conversationId: "room", viewer: viewer, clientId: alreadyQueued,
            content: "Existing", parentId: nil)
        try store.enqueueMessage(existing, clientId: alreadyQueued, envelope: PulseOutboxForward(kind: "text"))
        let image = PulseOutboxForward(kind: "image",
            uploadDataUrl: "data:image/jpeg;base64," + smallJPEG().base64EncodedString())
        let rows = ["fresh-operation", alreadyQueued].map { id in
            (message: TempMessages.make(conversationId: "room", viewer: viewer, clientId: id,
                content: "", parentId: nil, attachment: image), clientId: id, envelope: image)
        }
        XCTAssertThrowsError(try store.enqueueReviewedRoomPhotos(rows, owner: "me", room: "room", topic: nil))
        XCTAssertNil(try store.message(id: "local_fresh-operation"))
        XCTAssertEqual(try store.message(id: existing.id)?.content, "Existing")
        XCTAssertEqual(try store.outboxPending().map(\.clientId), [alreadyQueued])
    }

    func testRemotePreviewNamesCannotAddressParentOrSharedPath() {
        for name in ["..", ".", "", " \n"] { XCTAssertEqual(PulseMediaOpener.safePreviewName(name), "attachment") }
        XCTAssertEqual(PulseMediaOpener.safePreviewName("../notes.pdf"), "..-notes.pdf")
        XCTAssertFalse(PulseMediaOpener.safePreviewName("folder/notes.pdf").contains("/"))
        XCTAssertEqual(PulseMediaOpener.safePreviewName("report.pdf"), "report.pdf")
    }
}
