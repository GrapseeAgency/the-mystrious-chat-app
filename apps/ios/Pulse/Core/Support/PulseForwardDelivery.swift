import Foundation
import CoreFoundation

/// Copy supported content into a fresh durable operation, never another room's
/// parent/topic/reactions/anonymous identity. No network request precedes this commit.
@MainActor
enum PulseForwardDelivery {
    static func envelope(for source: WireChatMessage, now: Date = Date()) throws -> PulseOutboxForward {
        func refuse(_ message: String) -> PulseAPIClient.Failure { .init(kind: .validation, message: message) }
        guard !source.id.hasPrefix("local_"), source.viewOnce != true, source.deletedAt == nil, !source.hasUnrevealedMask,
              PulseRemediationLogic.isAlive(source.expiresAt, now: now) else { throw refuse("This message can't be forwarded.") }
        guard source.expiresAt == nil else { throw refuse("Disappearing messages stay in their original chat.") }
        guard source.mayPrepareForward(now: now) else { throw refuse("This private or unavailable message stays in its original chat.") }
        guard ["text", "image", "audio", "file", "sticker", "location"].contains(source.kind) else {
            throw refuse("This message type can't be forwarded. Open its original conversation instead.")
        }
        _ = try PulseTextDelivery.validatedContent(source.content, allowEmpty: source.kind != "text")
        if source.kind == "image", source.imagePath?.isEmpty != false { throw refuse("The image is unavailable.") }
        if source.kind == "audio", source.audioPath?.isEmpty != false || source.durationMs.map({ (1...600_000).contains($0) }) != true {
            throw refuse("The audio is unavailable.")
        }
        if source.kind == "file", source.filePath?.isEmpty != false || source.fileName?.isEmpty != false ||
            source.fileSize.map({ $0 > 0 }) != true { throw refuse("The file is unavailable.") }
        var payload: [String: Any]?
        if let raw = source.payload {
            guard raw.utf16.count <= 2048, let bytes = raw.data(using: .utf8),
                  let object = try JSONSerialization.jsonObject(with: bytes) as? [String: Any] else { throw refuse("Forward metadata is invalid.") }
            payload = object
        }
        guard payload?["effect"] as? String != "whisperline" else {
            throw refuse("Whisperline notes stay in their original private chat.")
        }
        if source.kind == "sticker" {
            guard let emoji = payload?["emoji"] as? String, !emoji.isEmpty, emoji.utf16.count <= 12 else { throw refuse("The sticker is unavailable.") }
        }
        if source.kind == "location" {
            guard let latitude = payload?["lat"] as? NSNumber, let longitude = payload?["lng"] as? NSNumber,
                  CFGetTypeID(latitude) != CFBooleanGetTypeID(), CFGetTypeID(longitude) != CFBooleanGetTypeID() else { throw refuse("The location is invalid.") }
            let lat = latitude.doubleValue, lng = longitude.doubleValue
            guard lat.isFinite, lng.isFinite, (-90...90).contains(lat), (-180...180).contains(lng) else { throw refuse("The location is invalid.") }
        }
        return PulseOutboxForward(kind: source.kind, imagePath: source.imagePath, audioPath: source.audioPath,
            durationMs: source.durationMs, filePath: source.filePath, fileName: source.fileName, fileSize: source.fileSize,
            payload: try PulseMessageOrigin.forwardPayload(source.payload))
    }

    nonisolated static func matchesReviewedSource(_ reviewed: WireChatMessage, _ live: WireChatMessage) -> Bool {
        live.id == reviewed.id && live.conversationId == reviewed.conversationId &&
            live.parentId == reviewed.parentId && live.topicId == reviewed.topicId &&
            live.senderId == reviewed.senderId && live.createdAt == reviewed.createdAt && live.editedAt == reviewed.editedAt &&
            live.kind == reviewed.kind && live.content.utf8.elementsEqual(reviewed.content.utf8) &&
            live.payload.map { Data($0.utf8) } == reviewed.payload.map { Data($0.utf8) } &&
            live.imagePath == reviewed.imagePath && live.audioPath == reviewed.audioPath && live.filePath == reviewed.filePath &&
            live.fileName == reviewed.fileName && live.fileSize == reviewed.fileSize && live.durationMs == reviewed.durationMs &&
            live.expiresAt == reviewed.expiresAt && live.mask == reviewed.mask && live.anon == reviewed.anon &&
            live.viewOnce == reviewed.viewOnce && live.deletedAt == nil && reviewed.deletedAt == nil
    }

    static func enqueue(source: WireChatMessage, targetId: String, viewer: PulseViewer, store: PulseStore) throws -> WireChatMessage {
        try Task.checkCancellation()
        guard !targetId.isEmpty, let current = try store.message(id: source.id), current.conversationId == source.conversationId else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Refresh the original message before forwarding it.")
        }
        guard matchesReviewedSource(source, current) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "The original message changed. Open it again before forwarding.")
        }
        var forward = try envelope(for: current)
        forward.reviewedSource = PulseReviewedForwardSource(roomId: source.conversationId, messageId: source.id,
            updatedAt: source.editedAt ?? source.createdAt, parentId: source.parentId, topicId: source.topicId)
        let id = UUID().uuidString
        var message = TempMessages.make(conversationId: targetId, viewer: viewer, clientId: id,
            content: current.content, parentId: nil, attachment: forward)
        message.payload = forward.payload
        try store.enqueueMessage(message, clientId: id, envelope: forward, forwarding: source)
        return message
    }
}
