import Foundation

/// Bounded upload bytes are journaled in the account's SQLite outbox, not a
/// temporary recorder/picker URL. No network call precedes this transaction.
@MainActor
enum PulseAttachmentDelivery {
    static let maximumPhotoBatchCount = 6

    static func enqueueReviewedPhotos(store: PulseStore, viewer: PulseViewer, conversationId: String,
                                      topicId: String?, jpegPhotos: [Data]) throws -> [WireChatMessage] {
        guard (2...maximumPhotoBatchCount).contains(jpegPhotos.count),
              jpegPhotos.allSatisfy({ data in
                  data.count > 3 && data.count <= 3_374_970 && data.starts(with: [UInt8(0xFF), 0xD8, 0xFF])
              }) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Choose two to six supported photos. Nothing was queued.")
        }
        let rows = jpegPhotos.map { jpeg -> (message: WireChatMessage, clientId: String, envelope: PulseOutboxForward) in
            let id = UUID().uuidString
            let envelope = PulseOutboxForward(kind: "image", topicId: topicId,
                uploadDataUrl: "data:image/jpeg;base64," + jpeg.base64EncodedString())
            let message = TempMessages.make(conversationId: conversationId, viewer: viewer,
                clientId: id, content: "", parentId: nil, topicId: topicId, attachment: envelope)
            return (message, id, envelope)
        }
        try store.enqueueReviewedRoomPhotos(rows, owner: viewer.id, room: conversationId, topic: topicId)
        return rows.map(\.message)
    }

    static func enqueue(store: PulseStore, viewer: PulseViewer, conversationId: String,
                        content: String, dataUrl: String, envelope: PulseOutboxForward,
                        stagedSelectionId: String? = nil,
                        replyTo: WireChatMessage? = nil, exactStagedAttachment: Bool = false) throws -> WireChatMessage {
        let content = try PulseTextDelivery.validatedContent(content, allowEmpty: true)
        let document = envelope.kind == "file"
        let gif = envelope.kind == "image" && dataUrl.hasPrefix(AnuxeveGIF.prefix)
        let limit = gif ? AnuxeveGIF.prefix.utf8.count + ((AnuxeveGIF.maximumBytes + 2) / 3) * 4
            : (document ? ((10 * 1024 * 1024 + 2) / 3) * 4 + 128 : 4_500_000)
        guard dataUrl.utf8.count <= limit else {
            throw PulseAPIClient.Failure(kind: .validation, message: document ? "Documents are limited to 10 MB." : "This photo or voice note is too large. Choose a smaller photo or shorter recording.")
        }
        guard ["image", "audio", "file"].contains(envelope.kind ?? ""),
              let comma = dataUrl.firstIndex(of: ","), dataUrl[..<comma].hasSuffix(";base64"),
              let bytes = Data(base64Encoded: String(dataUrl[dataUrl.index(after: comma)...])), !bytes.isEmpty else {
            throw PulseAPIClient.Failure(kind: .validation, message: "This attachment could not be read.")
        }
        let prefix = String(dataUrl[..<comma])
        let allowed: [String]
        switch envelope.kind {
        case "image": allowed = ["image/jpeg", "image/png", "image/webp", "image/gif"]
        case "audio": allowed = ["audio/mp4", "audio/aac", "audio/webm", "audio/mpeg", "audio/ogg", "audio/wav"]
        default: allowed = ["application/pdf", "application/zip", "text/plain", "text/csv"]
        }
        guard allowed.contains(where: { prefix == "data:\($0);base64" }),
              !document || bytes.count <= 10 * 1024 * 1024 else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Unsupported attachment type or size.")
        }
        // R42 parity - photos/voice carry the same DECODED ceiling the
        // 4,500,000-char encoded media cap implies (3,375,000 bytes), matching
        // the server's decoded check and the Android bounded readers.
        if gif, envelope.viewOnce == true || AnuxeveGIF.frameCount(bytes) == nil {
            throw PulseAPIClient.Failure(kind:.validation,message:"Choose a valid GIF for an ordinary image message.")
        }
        if !gif, !document, bytes.count > 3_375_000 {
            throw PulseAPIClient.Failure(kind: .validation, message: "This photo or voice note is too large. Choose a smaller photo or shorter recording.")
        }
        if envelope.kind == "audio" {
            guard let duration = envelope.durationMs, duration.isFinite, duration > 0, duration <= 600_000 else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Voice notes must be no longer than ten minutes.")
            }
        }
        var pending = envelope
        pending.uploadDataUrl = dataUrl
        pending.imagePath = nil; pending.filePath = nil; pending.audioPath = nil
        pending.replyToId = replyTo?.id ?? pending.replyToId
        if document {
            let name = pending.fileName?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
            guard !name.isEmpty, name.utf16.count <= 120 else {
                throw PulseAPIClient.Failure(kind: .validation, message: "Document names must contain 1–120 characters.")
            }
            pending.fileName = name
            pending.fileSize = bytes.count
        } else {
            // The gateway explicitly rejects document metadata on photos/audio.
            pending.fileName = nil; pending.fileSize = nil
        }
        let exact = gif || exactStagedAttachment
        if exact, (stagedSelectionId?.range(of:"^[A-Za-z0-9_-]{16,128}$",options:.regularExpression) == nil ||
                   !["image","audio","file"].contains(envelope.kind ?? "") || envelope.anon == true ||
                   (envelope.viewOnce == true && (envelope.kind != "image" || gif))) {
            throw PulseAPIClient.Failure(kind:.validation,message:"Save a named chat attachment before sending.")
        }
        let id = exact ? (stagedSelectionId ?? UUID().uuidString) : UUID().uuidString
        let alias = pending.anon == true ? PulseRemediationLogic.anonAlias(viewerId: viewer.id, conversationId: conversationId) : nil
        let message = TempMessages.make(conversationId: conversationId, viewer: viewer, clientId: id,
            content: content, parentId: pending.parentId, replyTo: replyTo, anon: pending.anon == true,
            anonAlias: alias, topicId: pending.topicId, attachment: pending)
        try store.enqueueMessage(message, clientId: id, envelope: pending, consumingStaged: stagedSelectionId, exactStagedAttachment: exact)
        return message
    }

    static func pendingLabel(_ message: WireChatMessage) -> String? {
        guard message.id.hasPrefix("local_") else { return nil }
        switch message.kind {
        case "image" where message.imagePath == nil: return "Photo queued"
        case "audio" where message.audioPath == nil: return "Voice note queued"
        case "file" where message.filePath == nil: return message.fileName ?? "Document queued"
        default: return nil
        }
    }
}
