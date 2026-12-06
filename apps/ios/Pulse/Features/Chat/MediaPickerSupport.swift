import SwiftUI
import CryptoKit
import UIKit
import PhotosUI
import UniformTypeIdentifiers
import ImageIO
import CoreTransferable

extension ChatPhotoQuality {
    static var selected:ChatPhotoQuality{
        ChatPhotoQuality(rawValue:UserDefaults.standard.string(forKey:PulsePrefs.chatPhotoQualityKey) ?? "") ?? .balanced
    }
}

/// In-memory handoff from a named, signed chat to a system picker. The
/// original destination and account are independent of the current composer.
@MainActor
struct ReviewedRoomMediaScope {
    let id = UUID()
    let signed: PulseProfileSignedScope
    let storage: ObjectIdentifier
    let visit: UUID
    let room: String
    let topic: String?
    let reply: String?
    let quality: ChatPhotoQuality

    init?(session: PulseSession, room: String, visit: UUID, topic: String? = nil, reply: String? = nil,
          requireVisible: Bool = true) {
        guard session.ready, let store = session.store,
              let signed = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room),
              reply?.hasPrefix("local_") != true,
              (requireVisible ? (session.isForeground && session.ownsRoomReadVisit(conversationId: room, entryID: visit)) :
                  session.recognizesRoomMediaVisit(conversationId: room, entryID: visit)) else { return nil }
        self.signed = signed; self.storage = ObjectIdentifier(store); self.room = room; self.visit = visit
        self.topic = topic; self.reply = reply; self.quality = ChatPhotoQuality.selected
    }

    func currentStore(_ session: PulseSession, requireVisible: Bool = false) -> PulseStore? {
        guard session.ready, let store = session.store, storage == ObjectIdentifier(store),
              signed == PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id, subject: room),
              (requireVisible ? (session.isForeground && session.ownsRoomReadVisit(conversationId: room, entryID: visit)) :
                  session.recognizesRoomMediaVisit(conversationId: room, entryID: visit)) else { return nil }
        return store
    }

    func stage(_ prepared: PreparedRoomMedia, in store: PulseStore, selectionId: String = UUID().uuidString) throws -> PulseStore.StagedAttachmentRow {
        guard storage == ObjectIdentifier(store) else { throw CocoaError(.userCancelled) }
        let staged = PulseStore.StagedAttachmentRow(selectionId: selectionId, conversationId: room,
            kind: prepared.kind, dataUrl: prepared.dataUrl, fileName: prepared.name,
            fileSize: prepared.byteCount, durationMs: prepared.durationMs, replyToId: reply, topicId: topic)
        guard try store.stageAttachmentIfVacant(staged) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Review or discard the existing attachment first.")
        }
        return staged
    }
}

struct PreparedRoomMedia: Sendable {
    let kind: String
    let dataUrl: String
    let byteCount: Int
    var name: String? = nil
    var durationMs: Double? = nil
    var photoPreview: Data? = nil

    static func photo(_ jpeg: Data) -> Self {
        Self(kind: "image", dataUrl: "data:image/jpeg;base64," + jpeg.base64EncodedString(),
             byteCount: jpeg.count, photoPreview: jpeg)
    }

    static func document(_ url: URL) async throws -> Self {
        let scoped = url.startAccessingSecurityScopedResource()
        defer { if scoped { url.stopAccessingSecurityScopedResource() } }
        let name = url.lastPathComponent.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let mime = PulseMediaSupport.mime(forExtension: url.pathExtension), name != ".", name != "..",
              !name.isEmpty, name.utf16.count <= 120, !name.contains("/"), !name.contains("\\"),
              !name.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) ||
                  [0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069].contains(Int($0.value)) }) else {
            throw PulseAPIClient.Failure(kind: .validation, message: "Choose a PDF, ZIP, TXT or CSV with a valid file name.")
        }
        let bytes = try await PulseMediaSupport.readDocument(url: url)
        try Task.checkCancellation()
        return Self(kind: "file", dataUrl: "data:\(mime);base64," + bytes.base64EncodedString(),
                    byteCount: bytes.count, name: name)
    }

    static func gif(_ url: URL) async throws -> Self {
        let work = Task.detached(priority: .userInitiated) { () throws -> Self in
            let bytes = try AnuxeveGIF.documentData(url)
            try Task.checkCancellation()
            return Self(kind: "image", dataUrl: AnuxeveGIF.dataURL(bytes), byteCount: bytes.count)
        }
        return try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
    }

    static func audio(_ url: URL) async throws -> Self {
        let work = Task.detached(priority: .userInitiated) { try await AnuxeveAudioAttachment.prepare(url) }
        let audio = try await withTaskCancellationHandler { try await work.value } onCancel: { work.cancel() }
        return Self(kind: "audio", dataUrl: audio.dataURL, byteCount: audio.size,
                    name: "Audio attachment", durationMs: audio.durationMS.rounded())
    }
}

enum ReviewedRoomMediaKind {
    case photo, camera, document, gif, audio
    var fileTypes: [UTType] {
        switch self {
        case .gif: return [.gif]
        case .audio: return AnuxeveAudioAttachment.fileTypes
        default: return PulseMediaSupport.documentTypes
        }
    }
}

/// Wave 1 media messaging support - the pure helpers behind the composer's
/// attach flow (spec §1.1 media upload contract):
///   • images are downscaled to ≤1280px and re-encoded JPEG q0.82 BEFORE the
///     base64 data-URL upload (web pulse-send parity),
///   • documents resolve to the exact mime whitelist the gateway accepts
///     (pdf/zip/txt/csv) and stay under the 10 MB ceiling,
///   • sizes humanize through ByteCountFormatter (web formatter parity).
enum PulseMediaSupport {
    /// Max image edge before the JPEG re-encode (spec §1.1, web parity).
    static let maxImageDimension: CGFloat = 1280
    static let imageQuality: CGFloat = 0.82
    /// Document ceiling - the server rejects heavier payloads (spec §1.1).
    static let maxDocumentBytes = 10 * 1024 * 1024
    /// Caption ceiling for staged media sends.
    /// R42 parity: captions ride the same 2000-character message limit the
    /// server, the Android mirror composer and AttachmentValidation enforce.
    static let maxCaptionLength = 2000

    static func limitedCaption(_ value: String) -> String {
        var remaining = maxCaptionLength
        return String(value.prefix { character in
            remaining -= character.utf16.count
            return remaining >= 0
        })
    }

    // images

    static let maxImageSourceBytes = 64 * 1024 * 1024

    /// R43 - peak-memory bound for the UNBOUNDED path: ONE source decode +
    /// JPEG re-encode at a time for background callers (the Photos transfer,
    /// fileImporter, the share-in sheet). Main-thread callers skip the lock:
    /// the main actor already serializes them, blocking main on a background
    /// decode would jank the UI, and the camera path's extra allocation is
    /// the bounded ≤1280px render, never a source decode. Android holds the
    /// same single-flight permit (ImagePreparation.withPreparationPermit).
    private static let decodeLock = NSLock()

    static func withDecodeGate<T>(_ body: () throws -> T) rethrows -> T {
        if Thread.isMainThread { return try body() }
        decodeLock.lock()
        defer { decodeLock.unlock() }
        return try body()
    }

    /// Camera already supplies a UIImage. Render only the bounded output instead
    /// of allocating another full-resolution JPEG and decoding it again.
    @MainActor
    static func downscaledJPEGData(from image: UIImage,chat quality:ChatPhotoQuality?=nil) -> Data? {
        let width = image.size.width * image.scale, height = image.size.height * image.scale
        guard width.isFinite, height.isFinite, width > 0, height > 0 else { return nil }
        let scale = min(1, (quality?.maxEdge ?? maxImageDimension) / max(width, height))
        let size = CGSize(width: max(1, (width * scale).rounded(.down)), height: max(1, (height * scale).rounded(.down)))
        let format = UIGraphicsImageRendererFormat()
        format.scale = 1; format.opaque = true
        let rendered = UIGraphicsImageRenderer(size: size, format: format).image { context in
            UIColor.white.setFill(); context.fill(CGRect(origin: .zero, size: size))
            image.draw(in: CGRect(origin: .zero, size: size))
        }
        var compression=quality?.compression ?? imageQuality
        var data=rendered.jpegData(compressionQuality:compression)
        if quality != nil{
            while let current=data,current.count>3_375_000,compression>0.55{
                compression=max(0.55,compression-0.12)
                data=rendered.jpegData(compressionQuality:compression)
            }
            if (data?.count ?? 0)>3_375_000{return nil}
        }
        return data
    }

    static func downscaledJPEGData(from data: Data,chat quality:ChatPhotoQuality?=nil) -> Data? {
        guard data.count <= maxImageSourceBytes,
              let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary) else { return nil }
        return withDecodeGate { downscaledJPEGData(source:source,chat:quality) }
    }

    /// PhotosPicker supplies a temporary file. Decode it inside the transfer closure,
    /// while its access is valid, without loading a full-resolution Data/UIImage first.
    static func downscaledJPEGData(from url: URL,chat quality:ChatPhotoQuality?=nil) -> Data? {
        guard url.isFileURL,
              let size = try? url.resourceValues(forKeys: [.fileSizeKey]).fileSize,
              size <= maxImageSourceBytes,
              let source = CGImageSourceCreateWithURL(url as CFURL, [kCGImageSourceShouldCache: false] as CFDictionary) else { return nil }
        return withDecodeGate { downscaledJPEGData(source:source,chat:quality) }
    }

    private static func downscaledJPEGData(source: CGImageSource,chat quality:ChatPhotoQuality?) -> Data? {
        let edge=Int(quality?.maxEdge ?? maxImageDimension)
        let options: [CFString: Any] = [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: edge,
            kCGImageSourceShouldCacheImmediately: true,
        ]
        guard let image = CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary),
              image.width > 0, image.height > 0,
              image.width<=edge,image.height<=edge,
              let context = CGContext(data: nil, width: image.width, height: image.height,
                bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
        // Match Android's explicit white background for transparent PNG/HEIC input.
        context.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        let rect = CGRect(x: 0, y: 0, width: CGFloat(image.width), height: CGFloat(image.height))
        context.fill(rect)
        context.draw(image, in: rect)
        guard let opaque = context.makeImage() else { return nil }
        func encode(_ compression:CGFloat)->Data?{
            let data=NSMutableData()
            guard let destination=CGImageDestinationCreateWithData(data as CFMutableData,UTType.jpeg.identifier as CFString,1,nil) else{return nil}
            CGImageDestinationAddImage(destination,opaque,[kCGImageDestinationLossyCompressionQuality:compression] as CFDictionary)
            return CGImageDestinationFinalize(destination) ? data as Data : nil
        }
        var compression=quality?.compression ?? imageQuality
        var result=encode(compression)
        if quality != nil{
            while let current=result,current.count>3_375_000,compression>0.55{
                compression=max(0.55,compression-0.12);result=encode(compression)
            }
            if (result?.count ?? 0)>3_375_000{return nil}
        }
        return result
    }

    // documents

    /// fileImporter whitelist - pdf/zip/txt/csv only (the mime map below is
    /// the full upload contract; UTType(filenameExtension:) is failable so
    /// the array is built with compactMap).
    static var documentTypes: [UTType] {
        [.pdf, .zip, .plainText, .commaSeparatedText, UTType(filenameExtension: "csv")].compactMap { $0 }
    }

    /// R43 - a hung document provider (an iCloud placeholder, a stalled file
    /// provider) blocks INSIDE stream.read, past every checkCancellation in
    /// the chunk loop - the exact "Blocked OS reads" checklist gap. Closing
    /// the stream unblocks pipe-backed provider reads on the spot, so this
    /// read races cancellation AND the deadline, and whichever fires first
    /// closes the stream. (A provider that ignores close stays wedged until
    /// the OS gives up - a documented platform limit, not a silent hang.)
    static let documentReadDeadline: TimeInterval = 120

    static func readDocument(url: URL) async throws -> Data {
        try await readSelectedFile(url: url, maximumBytes: maxDocumentBytes)
    }

    static func readSelectedFile(url: URL, maximumBytes: Int) async throws -> Data {
        guard url.isFileURL else { throw CocoaError(.fileReadUnsupportedScheme) }
        guard let stream = InputStream(url: url) else { throw CocoaError(.fileReadUnknown) }
        return try await readDocument(stream: stream, maximumBytes: maximumBytes)
    }

    static func readDocument(stream: InputStream, deadline: TimeInterval = documentReadDeadline,
                             maximumBytes: Int = maxDocumentBytes) async throws -> Data {
        // An already-cancelled caller fails here and now (the bridge below
        // only propagates cancellation that lands mid-read).
        try Task.checkCancellation()
        let lock = NSLock()
        var closed = false
        var finished = false
        var timedOut = false
        func closeOnce(deadline: Bool = false) {
            lock.lock()
            let shouldClose = !closed && !(deadline && finished)
            if shouldClose { closed = true; timedOut = deadline }
            lock.unlock()
            if shouldClose { stream.close() }
        }
        func verifyComplete() throws {
            lock.lock()
            finished = true
            let exceeded = timedOut
            lock.unlock()
            if exceeded { throw PulseAPIClient.Failure(kind: .validation,
                message: "The file provider timed out before delivering the complete selection.") }
        }
        let watchdog = DispatchWorkItem { closeOnce(deadline: true) }
        DispatchQueue.global(qos: .userInitiated).asyncAfter(deadline: .now() + deadline, execute: watchdog)
        defer { watchdog.cancel(); closeOnce() }
        let read: () throws -> Data = {
            stream.open()
            defer { closeOnce() }
            var result = Data()
            var buffer = [UInt8](repeating: 0, count: 64 * 1024)
            while true {
                try Task.checkCancellation()
                let count = stream.read(&buffer, maxLength: buffer.count)
                if count < 0 { throw stream.streamError ?? CocoaError(.fileReadUnknown) }
                if count == 0 { break }
                guard count <= maximumBytes, result.count <= maximumBytes - count else {
                    if maximumBytes == maxDocumentBytes {
                        throw PulseAPIClient.Failure(kind: .validation, message: "Documents are limited to 10 MB.")
                    }
                    throw CocoaError(.fileReadTooLarge)
                }
                result.append(contentsOf: buffer.prefix(count))
            }
            try verifyComplete()
            guard !result.isEmpty else { throw PulseAPIClient.Failure(kind: .validation, message: "The selected file is empty.") }
            return result
        }
        // The blocking loop runs on a GLOBAL GCD thread, never on the
        // cooperative pool (a hung provider would otherwise pin a pool
        // thread for the whole 120s deadline window), and the caller's
        // cancellation is propagated by hand: outer cancel -> inner cancel
        // -> closeOnce() unblocks the wedged provider read. The inner
        // closure is explicitly async so the cancellation-handler overload
        // resolves cleanly (a sync closure inside picked the async overload).
        let inner = Task.detached(priority: .userInitiated) { () async throws -> Data in
            try await withTaskCancellationHandler {
                try await withCheckedThrowingContinuation { (cont: CheckedContinuation<Data, Error>) in
                    DispatchQueue.global(qos: .userInitiated).async {
                        cont.resume(with: Result { try read() })
                    }
                }
            } onCancel: {
                closeOnce()
            }
        }
        let result = try await withTaskCancellationHandler {
            try await inner.value
        } onCancel: {
            inner.cancel()
        }
        try Task.checkCancellation()
        return result
    }

    /// Extension → mime, the exact map the gateway's /api/uploads accepts
    /// for documents (unknown extensions are rejected before upload).
    static func mime(forExtension ext: String) -> String? {
        switch ext.lowercased() {
        case "pdf": return "application/pdf"
        case "zip": return "application/zip"
        case "txt": return "text/plain"
        case "csv": return "text/csv"
        default: return nil
        }
    }

    /// Base64 data-URL for the POST /api/uploads JSON body (NOT multipart).
    static func dataUrl(mime: String, data: Data) -> String {
        "data:\(mime);base64,\(data.base64EncodedString())"
    }

    /// ByteCountFormatter humanization for the file bubble ("1.2 MB").
    static func humanized(bytes: Int) -> String {
        ByteCountFormatter.string(fromByteCount: Int64(bytes), countStyle: .file)
    }
}

/// Only the small prepared JPEG escapes the temporary-file transfer scope.
struct PulsePickedPhoto: Transferable {
    let jpeg: Data
    static var transferRepresentation: some TransferRepresentation {
        FileRepresentation(importedContentType: .image) { received in
            try Task.checkCancellation()
            guard let jpeg = PulseMediaSupport.downscaledJPEGData(from: received.file) else { throw CocoaError(.fileReadCorruptFile) }
            try Task.checkCancellation()
            return PulsePickedPhoto(jpeg: jpeg)
        }
    }
}

/// A concrete transfer type binds the selected preset even when a cloud
/// provider delivers the file later. Only the prepared bytes leave its scope.
enum PulsePickedChatPhoto {
    private protocol Preset {
        static var quality: ChatPhotoQuality { get }
    }
    private enum Saver: Preset { static let quality = ChatPhotoQuality.saver }
    private enum Balanced: Preset { static let quality = ChatPhotoQuality.balanced }
    private enum Detail: Preset { static let quality = ChatPhotoQuality.detail }

    private struct Prepared<P: Preset>: Transferable {
        let jpeg: Data

        static var transferRepresentation: some TransferRepresentation {
            FileRepresentation(importedContentType: .image) { received in
                try Task.checkCancellation()
                guard let jpeg = PulseMediaSupport.downscaledJPEGData(from: received.file, chat: P.quality) else {
                    throw CocoaError(.fileReadCorruptFile)
                }
                try Task.checkCancellation()
                return Prepared<P>(jpeg: jpeg)
            }
        }
    }

    static func load(_ item: PhotosPickerItem, quality: ChatPhotoQuality) async throws -> Data {
        let jpeg: Data?
        switch quality {
        case .saver: jpeg = try await item.loadTransferable(type: Prepared<Saver>.self)?.jpeg
        case .balanced: jpeg = try await item.loadTransferable(type: Prepared<Balanced>.self)?.jpeg
        case .detail: jpeg = try await item.loadTransferable(type: Prepared<Detail>.self)?.jpeg
        }
        guard let jpeg else { throw CocoaError(.fileReadCorruptFile) }
        return jpeg
    }
}

/// Identifiable wrappers so `.fullScreenCover(item:)` can drive the media
/// surfaces (image lightbox, QuickLook document preview) from room state.
struct PulseViewedOncePhoto {
    let message: WireChatMessage
    let bytes: Data
    let scope: PulseProfileSignedScope
    let storeIdentity: ObjectIdentifier

    @MainActor func owns(_ session: PulseSession) -> Bool {
        guard let store = session.store, ObjectIdentifier(store) == storeIdentity,
              session.isForeground, session.activeRoomId == message.conversationId, !UIScreen.main.isCaptured,
              scope == PulseProfileSignedScope(session.sessionGeneration, session.api,
                  viewer: session.viewer?.id, subject: message.conversationId),
              let row = try? store.message(id: message.id), row.viewedAt != nil, row.deletedAt == nil,
              row.imagePath == message.imagePath, PulseRemediationLogic.isAlive(row.expiresAt) else { return false }
        if let rootId = message.parentId {
            guard !session.threadAccessDenied(rootId: rootId), let root = try? store.message(id: rootId),
                  PulseRemediationLogic.threadRootAvailable(root, roomId: message.conversationId, rootId: rootId) else { return false }
        }
        return true
    }
}

struct MediaLightboxTarget: Identifiable {
    let id = UUID()
    let url: URL?
    let caption: String
    var expiresAt: String? = nil
    var singleUse = false
    var reviewedPhoto: WireChatMessage? = nil
    var oncePhoto: PulseViewedOncePhoto? = nil
}

struct QuickLookTarget: Identifiable {
    let id = UUID()
    let url: URL
}

/// Cache-only files created from the exact signed reader. Never includes
/// the user's drafts, captured audio, exported copies, or account database.
enum PulsePrivateRoomCopies {
    private final class State: @unchecked Sendable {
        let lock = NSLock()
        var retired = Set<String>()
    }
    private static let state = State()

    nonisolated static func scope(_ client: PulseAPIClient) -> String? {
        guard let origin = PulsePushProvenance.normalize(client.baseURL.absoluteString),
              !client.userId.isEmpty, let credential = client.authToken, !credential.isEmpty else { return nil }
        let value = [origin, client.userId, credential].map { "\($0.utf8.count):\($0)" }.joined()
        return SHA256.hash(data: Data(("room-copy:v1:" + value).utf8)).map { String(format: "%02x", $0) }.joined()
    }

    private nonisolated static func root() -> URL {
        FileManager.default.temporaryDirectory.appendingPathComponent("pulse-private-room-v1", isDirectory: true)
    }

    nonisolated static func available(_ scope: String) -> Bool {
        state.lock.lock(); defer { state.lock.unlock() }
        return !state.retired.contains(scope)
    }

    nonisolated static func create(_ scope: String, prefix: String) throws -> URL {
        let manager = FileManager.default
        state.lock.lock(); defer { state.lock.unlock() }
        guard !state.retired.contains(scope) else { throw CancellationError() }
        try Task.checkCancellation()
        let base = root().appendingPathComponent(scope, isDirectory: true)
        try manager.createDirectory(at: base, withIntermediateDirectories: true,
                                    attributes: [.protectionKey: FileProtectionType.complete])
        let old = Date().addingTimeInterval(-1800)
        if let children = try? manager.contentsOfDirectory(at: base, includingPropertiesForKeys: [.contentModificationDateKey]) {
            for child in children.prefix(64) where child.lastPathComponent.hasPrefix(prefix) {
                if let updated = try? child.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate,
                   updated < old {
                    try? manager.removeItem(at: child)
                }
            }
        }
        let directory = base.appendingPathComponent(prefix + UUID().uuidString, isDirectory: true)
        try manager.createDirectory(at: directory, withIntermediateDirectories: false,
                                    attributes: [.protectionKey: FileProtectionType.complete])
        return directory
    }

    /// Detach this credential's copies before queueing removal. An old
    /// continuation cannot recreate the retired namespace.
    nonisolated static func retire(_ client: PulseAPIClient) {
        guard let scope = scope(client) else { return }
        state.lock.lock()
        state.retired.insert(scope)
        let base = root()
        let detached = base.appendingPathComponent("retired-" + UUID().uuidString, isDirectory: true)
        let moved = (try? FileManager.default.moveItem(at: base.appendingPathComponent(scope, isDirectory: true),
                                                      to: detached)) != nil
        state.lock.unlock()
        if moved {
            DispatchQueue.global(qos: .utility).async { try? FileManager.default.removeItem(at: detached) }
        }
    }
}

/// Shared media-open plumbing for the river and threads.
enum PulseMediaOpener {
    struct ReviewedAttachment: Sendable {
        let url: URL
        let mime: String
        let byteLength: Int64
        let digest: String
        let reviewedAt: TimeInterval
        let expiresAt: Date?
    }

    /// Read the exact message through the room endpoint even when cached wire
    /// data still carries a legacy upload filename. Never chase that filename.
    nonisolated static func scopedDocument(_ message: WireChatMessage, client: PulseAPIClient) async throws -> ReviewedAttachment {
        try await scopedAttachment(message, client: client, audio: false)
    }

    nonisolated static func scopedVoice(_ message: WireChatMessage, client: PulseAPIClient) async throws -> ReviewedAttachment {
        try await scopedAttachment(message, client: client, audio: true)
    }

    private nonisolated static func scopedAttachment(_ message: WireChatMessage, client: PulseAPIClient, audio: Bool) async throws -> ReviewedAttachment {
        let unavailable = PulseAPIClient.Failure(kind: .validation, message: audio ? "Voice note unavailable." : "Document unavailable.")
        let wirePath = audio ? message.audioPath : message.filePath
        let legacyExtensions = audio ? "m4a|aac|webm|mp3|ogg|wav" : "pdf|zip|txt|csv|bin"
        let scratchPrefix = audio ? "pulse-chataudio-" : "pulse-chatdoc-"
        guard let path = wirePath, message.kind == (audio ? "audio" : "file"), message.deletedAt == nil, message.viewOnce != true,
              message.expiresAt.map({ PulseFormat.date($0).map { $0 > Date() } ?? false }) ?? true,
              message.conversationId.range(of: "^[A-Za-z0-9_-]{1,128}$", options: .regularExpression) != nil,
              !message.id.hasPrefix("local_"),
              message.id.range(of: "^[A-Za-z0-9_-]{1,128}$", options: .regularExpression) != nil,
              let credential = client.authToken, !credential.isEmpty,
              let copyScope = PulsePrivateRoomCopies.scope(client), PulsePrivateRoomCopies.available(copyScope) else { throw unavailable }
        let route = "/api/v2/rooms/\(message.conversationId)/attachments/\(message.id)"
        let prefix = "/api/uploads/"
        let legacy = path.hasPrefix(prefix) ? String(path.dropFirst(prefix.count)) : path
        guard path == route || legacy.range(of: "^[a-f0-9]{32}[.](\(legacyExtensions))$", options: .regularExpression) != nil,
              PulsePushProvenance.normalize(client.baseURL.absoluteString) != nil else { throw unavailable }
        let url = PulseAPIClient.requestURL(baseURL: client.baseURL, path: route)
        guard url.scheme == "https", url.host?.lowercased() == client.baseURL.host?.lowercased(),
              url.port == client.baseURL.port, url.user == nil, url.fragment == nil, url != client.baseURL else { throw unavailable }
        let limit = Int64(PulseMediaSupport.maxDocumentBytes)
        let expectedBytes = message.fileSize.map { Int64($0) }
        if let size = expectedBytes, !(1...limit).contains(size) { throw unavailable }
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 8)
        request.setValue("Bearer " + credential, forHTTPHeaderField: "Authorization")
        request.setValue("no-store", forHTTPHeaderField: "Cache-Control")
        request.setValue("identity", forHTTPHeaderField: "Accept-Encoding")
        let configuration = URLSessionConfiguration.ephemeral
        configuration.urlCache = nil; configuration.httpCookieStorage = nil; configuration.httpShouldSetCookies = false
        configuration.timeoutIntervalForResource = 22
        let network = URLSession(configuration: configuration, delegate: ChatDocumentNoRedirect(), delegateQueue: nil)
        defer { network.invalidateAndCancel() }
        let (stream, response) = try await network.bytes(for: request)
        guard let http = response as? HTTPURLResponse, http.statusCode == 200,
              response.expectedContentLength <= limit else { throw unavailable }
        if let size = expectedBytes, response.expectedContentLength >= 0, response.expectedContentLength != size { throw unavailable }
        let ext: String
        let mime = response.mimeType?.lowercased()
        if audio {
            switch mime {
            case "audio/mp4", "audio/x-m4a": ext = "m4a"
            case "audio/aac": ext = "aac"
            case "audio/webm": ext = "webm"
            case "audio/mpeg": ext = "mp3"
            case "audio/ogg": ext = "ogg"
            case "audio/wav", "audio/x-wav": ext = "wav"
            default: throw unavailable
            }
        } else {
            switch mime {
            case "application/pdf": ext = "pdf"
            case "application/zip": ext = "zip"
            case "text/plain": ext = "txt"
            case "text/csv": ext = "csv"
            case "application/octet-stream": ext = "bin"
            default: throw unavailable
            }
        }
        let directory = try PulsePrivateRoomCopies.create(copyScope, prefix: scratchPrefix)
        var success = false
        defer { if !success { try? FileManager.default.removeItem(at: directory) } }
        let stem = ((audio ? "voice" : message.fileName ?? "document") as NSString).deletingPathExtension
        let safe = safePreviewName(stem)
        let local = directory.appendingPathComponent(safe + "." + ext)
        guard FileManager.default.createFile(atPath: local.path, contents: nil, attributes: [.protectionKey: FileProtectionType.complete]) else { throw unavailable }
        let file = try FileHandle(forWritingTo: local)
        defer { try? file.close() }
        var buffer = Data()
        buffer.reserveCapacity(32 * 1024)
        var total: Int64 = 0
        var digest = SHA256()
        for try await byte in stream {
            try Task.checkCancellation()
            total += 1
            guard total <= limit, expectedBytes.map({ total <= $0 }) ?? true else { throw unavailable }
            buffer.append(byte)
            if buffer.count == 32 * 1024 {
                try file.write(contentsOf: buffer)
                digest.update(data: buffer)
                buffer.removeAll(keepingCapacity: true)
            }
        }
        guard total > 0, expectedBytes.map({ total == $0 }) ?? true,
              response.expectedContentLength < 0 || response.expectedContentLength == total else { throw unavailable }
        if !buffer.isEmpty {
            try file.write(contentsOf: buffer)
            digest.update(data: buffer)
        }
        guard let mime else { throw unavailable }
        let sum = digest.finalize().map { String(format: "%02x", $0) }.joined()
        let reviewedAt = ProcessInfo.processInfo.systemUptime
        let expiresAt = try await client.confirmDownloadedRoomAttachment(room: message.conversationId, message: message.id,
                                                                         mime: mime, length: total, digest: sum)
        try Task.checkCancellation()
        guard PulsePrivateRoomCopies.available(copyScope) else { throw CancellationError() }
        success = true
        return ReviewedAttachment(url: local, mime: mime, byteLength: total, digest: sum,
                                  reviewedAt: reviewedAt, expiresAt: expiresAt)
    }

    static func safePreviewName(_ name: String) -> String {
        let clean = name.components(separatedBy: .controlCharacters).joined()
            .replacingOccurrences(of: "/", with: "-").replacingOccurrences(of: "\\", with: "-")
            .trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty, clean != ".", clean != ".." else { return "attachment" }
        var bounded = String(clean.prefix(120))
        while bounded.utf8.count > 200 { bounded.removeLast() }
        return bounded.isEmpty ? "attachment" : bounded
    }

    /// Resolves a message's media URL: images win, then stored documents.
    static func url(for message: WireChatMessage) -> URL? {
        if message.imagePath != nil {
            return PulseEndpoints.mediaURL(message.imagePath)
        }
        return PulseEndpoints.mediaURL(message.filePath)
    }
}

/// Full-screen image lightbox - black stage, pinch + double-tap zoom,
/// caption, Done. Native mirror of the web lightbox dialog (no DOM).
struct MediaLightboxView: View {
    let url: URL?
    let caption: String
    var expiresAt: String? = nil

    var singleUse = false
    var reviewedPhoto: WireChatMessage? = nil
    var oncePhoto: PulseViewedOncePhoto? = nil
    var session: PulseSession? = nil
    @Environment(\.scenePhase) private var scenePhase
    @Environment(\.chatPhotoEnvironment) private var photoEnvironment
    @Environment(\.pulseBotanicalTheme) private var botanicalTheme
    @State private var captureActive = UIScreen.main.isCaptured

    @Environment(\.dismiss) private var dismiss
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var zoom: CGFloat = 1
    @State private var pinchBase: CGFloat = 1

    private var themedChrome: Bool {
        !singleUse && botanicalTheme.seasonalAppearance != nil
    }

    var body: some View {
        ZStack {
            Color.black.ignoresSafeArea()
            VStack(spacing: 12) {
                Spacer(minLength: 0)
                if url != nil || reviewedPhoto != nil || oncePhoto != nil {
                    ScrollView([.horizontal, .vertical]) {
                        Group {
                            if singleUse {
                                if scenePhase == .active && !captureActive, let oncePhoto, let session {
                                    ReviewedSingleUsePhoto(opening: oncePhoto, session: session)
                                }
                            } else if let reviewedPhoto, let session {
                                ChatPhotoDownload(key: reviewedPhoto.conversationId + "|" + reviewedPhoto.id, explicitOpen: true) { load in
                                    ReviewedChatPhoto(session: session, message: reviewedPhoto, load: load) { image in
                                        Image(uiImage: image).resizable().scaledToFit()
                                    } placeholder: {
                                        ProgressView().tint(themedChrome ? PulseTheme.emberGlowTop : .white)
                                            .accessibilityLabel("Loading photo").frame(width: 240, height: 240)
                                    }
                                }
                            } else if let url {
                                ChatPhotoDownload(key: url.absoluteString, explicitOpen: true) { load in
                                    PulseMediaImage(url: url, requireFreshAuthorization: true, onFailure: load.onFailure) { image in
                                        Image(uiImage: image).resizable().scaledToFit()
                                    } placeholder: {
                                        ProgressView()
                                            .tint(themedChrome ? PulseTheme.emberGlowTop : Color.white)
                                            .accessibilityLabel("Loading photo")
                                            .frame(width: 240, height: 240)
                                    }
                                }
                            }
                        }
                        .frame(maxWidth: .infinity, maxHeight: .infinity)
                        .scaleEffect(zoom)
                        .gesture(pinchGesture)
                        .onTapGesture(count: 2) { toggleZoom() }
                    }
                    .ignoresSafeArea(edges: .bottom)
                } else {
                    Label("Unavailable", systemImage: "exclamationmark.circle.fill")
                        .foregroundStyle(.white.opacity(0.7))
                }
                Spacer(minLength: 0)
                if !caption.isEmpty {
                    Text(caption)
                        .font(.subheadline)
                        .foregroundStyle(.white.opacity(0.85))
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 24)
                        .padding(.bottom, 12)
                }
            }.opacity(scenePhase != .active || (singleUse ? captureActive : photoEnvironment.session == nil) ? 0 : 1)
        }
        .overlay(alignment: .topTrailing) {
            Button {
                dismiss()
            } label: {
                Image(systemName: "xmark")
                    .font(.system(size: 15, weight: .semibold))
                    .foregroundStyle(themedChrome ? PulseTheme.emberGlowTop : Color.white)
                    .frame(width: themedChrome ? 44 : 34, height: themedChrome ? 44 : 34)
                    .background(Circle().fill(themedChrome ? PulseTheme.emberChrome : Color.white.opacity(0.16)))
                    .overlay(Circle().strokeBorder(
                        themedChrome ? PulseTheme.emberGlowTop.opacity(0.52) : .clear,
                        lineWidth: 1
                    ))
                    .contentShape(Circle())
            }
            .buttonStyle(PulseButtonStyle())
            .padding(.trailing, 16)
            .padding(.top, 8)
            .accessibilityLabel("Close")
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .background || (singleUse && phase != .active) { dismiss() }
        }
        .onChange(of: photoEnvironment.session) { _, _ in if !singleUse { dismiss() } }
        .onReceive(NotificationCenter.default.publisher(for: UIScreen.capturedDidChangeNotification)) { _ in
            captureActive = UIScreen.main.isCaptured
            if singleUse && captureActive { dismiss() }
        }
        .onAppear { if singleUse && captureActive { dismiss() } }
        .task(id: expiresAt) {
            guard let stamp = expiresAt, let deadline = PulseFormat.date(stamp) else { return }
            while !Task.isCancelled {
                let remaining = deadline.timeIntervalSinceNow
                if remaining <= 0 { dismiss(); return }
                do { try await Task.sleep(nanoseconds: UInt64(min(remaining, 30) * 1_000_000_000)) }
                catch { return }
            }
        }
        .animation(reduceMotion ? nil : .easeInOut(duration: 0.2), value: zoom)
    }

    private var pinchGesture: some Gesture {
        MagnificationGesture()
            .onChanged { value in
                zoom = max(1, pinchBase * value)
            }
            .onEnded { _ in
                pinchBase = zoom
                if zoom < 1 { resetZoom() }
            }
    }

    private func toggleZoom() {
        if zoom > 1 {
            resetZoom()
        } else {
            withAnimation(reduceMotion ? nil : .easeInOut(duration: 0.2)) {
                zoom = 2.5
                pinchBase = 2.5
            }
        }
    }

    private func resetZoom() {
        withAnimation(reduceMotion ? nil : .easeInOut(duration: 0.2)) {
            zoom = 1
            pinchBase = 1
        }
    }
}

/// No shared URL/image cache for a granted one-time photo. The bytes live only in this view.
@MainActor
private struct ReviewedSingleUsePhoto: View {
    let opening: PulseViewedOncePhoto
    @ObservedObject var session: PulseSession
    @Environment(\.dismiss) private var dismiss
    @State private var image: UIImage?
    @State private var error = false

    var body: some View {
        Group {
            if let image, opening.owns(session) { Image(uiImage: image).resizable().scaledToFit() }
            else if error { Text("The photo could not be displayed.").foregroundStyle(.white) }
            else { ProgressView().tint(.white).frame(width: 240, height: 240) }
        }
        .task(id: opening.message.id) {
            guard opening.owns(session) else { dismiss(); return }
            let bytes = opening.bytes
            let decoder = Task.detached(priority: .userInitiated) { Self.decode(bytes) }
            let result = await withTaskCancellationHandler { await decoder.value } onCancel: { decoder.cancel() }
            guard !Task.isCancelled, opening.owns(session) else { return }
            guard let bitmap = result else { error = true; return }
            image = UIImage(cgImage: bitmap)
        }
        .onChange(of: opening.owns(session)) { _, valid in if !valid { image = nil; dismiss() } }
        .onReceive(session.messageVisibilityClock) { _ in
            if !opening.owns(session) { image = nil; dismiss() }
        }
        .onDisappear { image = nil }
    }

    private nonisolated static func decode(_ bytes: Data) -> CGImage? {
        guard !Task.isCancelled,
              let source = CGImageSourceCreateWithData(bytes as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              CGImageSourceGetCount(source) == 1,
              let sizes = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let width = sizes[kCGImagePropertyPixelWidth] as? NSNumber,
              let height = sizes[kCGImagePropertyPixelHeight] as? NSNumber,
              (1...8192).contains(width.intValue), (1...8192).contains(height.intValue),
              width.intValue * height.intValue <= 25_000_000 else { return nil }
        return CGImageSourceCreateThumbnailAtIndex(source, 0, [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 2560
        ] as CFDictionary)
    }

}

private final class ChatDocumentNoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse, newRequest: URLRequest,
                    completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

@MainActor
struct SignedChatDocumentButton<LabelContent: View>: View {
    private struct Source: Equatable {
        let scope: PulseProfileSignedScope
        let message: String
        let path: String
        let parent: String?
        let expiry: String?
    }
    @ObservedObject var session: PulseSession
    let message: WireChatMessage
    @ViewBuilder var label: (Bool) -> LabelContent
    @Environment(\.scenePhase) private var phase
    @State private var task: Task<Void, Never>?
    @State private var attempt: UUID?
    @State private var target: QuickLookTarget?
    @State private var previewWatch: Task<Void, Never>?
    @State private var previewUntil: TimeInterval = 0
    @State private var failure = false

    private var source: Source? {
        guard phase == .active, session.ready, session.isForeground, message.kind == "file",
              message.deletedAt == nil, message.viewOnce != true,
              message.expiresAt.map({ PulseFormat.date($0).map { $0 > Date() } ?? false }) ?? true,
              let path = message.filePath,
              let signed = PulseProfileSignedScope(session.sessionGeneration, session.api, viewer: session.viewer?.id,
                                                   subject: message.conversationId) else { return nil }
        return Source(scope: signed, message: message.id, path: path, parent: message.parentId, expiry: message.expiresAt)
    }

    var body: some View {
        Button(action: open) { label(attempt != nil) }
            .buttonStyle(.plain)
            .disabled(attempt != nil || target != nil || source == nil)
            .accessibilityValue(attempt == nil ? "" : "Downloading")
            .sheet(item: $target, onDismiss: stopPreviewWatch) { item in
                Group {
                    if target?.id == item.id, ProcessInfo.processInfo.systemUptime < previewUntil, stillOwnsDocument() {
                        QuickLookView(url: item.url)
                    } else {
                        Text("Document access is no longer available.")
                    }
                }
                    .ignoresSafeArea()
                    .onAppear { session.setTransientReadObscured(item.id, true) }
                    .onDisappear {
                        session.setTransientReadObscured(item.id, false)
                        try? FileManager.default.removeItem(at: item.url.deletingLastPathComponent())
                    }
            }
            .alert("Document access could not be confirmed", isPresented: $failure) { Button("OK", role: .cancel) {} }
            .onChange(of: source) { _, _ in retire() }
            .onDisappear { retire() }
            .onReceive(session.messageVisibilityClock) { _ in
                if target != nil && !stillOwnsDocument() { retire() }
            }
            .task(id: previewUntil) {
                let end = previewUntil
                guard end > 0, let id = target?.id else { return }
                let remaining = max(0, end - ProcessInfo.processInfo.systemUptime)
                do { try await Task.sleep(for: .seconds(remaining)) } catch { return }
                if !Task.isCancelled, target?.id == id, previewUntil == end {
                    retire()
                    failure = true
                }
            }
            .task(id: message.expiresAt) {
                guard let timestamp = message.expiresAt, let expiry = PulseFormat.date(timestamp) else { return }
                while !Task.isCancelled {
                    let wait = expiry.timeIntervalSinceNow
                    if wait <= 0 { retire(); return }
                    do { try await Task.sleep(nanoseconds: UInt64(min(wait, 3600) * 1_000_000_000)) } catch { return }
                }
            }
    }

    private func stillOwnsDocument() -> Bool {
        guard let source, let store = session.store, (try? store.isDmRetired(source.scope.subject)) == false,
              let current = try? store.message(id: source.message),
              current.conversationId == source.scope.subject, current.parentId == source.parent,
              current.kind == "file", current.deletedAt == nil, current.viewOnce != true, current.filePath == source.path,
              current.expiresAt == source.expiry,
              current.expiresAt.map({ PulseFormat.date($0).map { $0 > Date() } ?? false }) ?? true else { return false }
        if let root = source.parent {
            guard !session.threadAccessDenied(rootId: root), let parent = try? store.message(id: root),
                  PulseRemediationLogic.threadRootAvailable(parent, roomId: source.scope.subject, rootId: root) else { return false }
        }
        return true
    }

    private func open() {
        guard task == nil, target == nil, let source, stillOwnsDocument() else { return }
        let client = session.api
        let identity = UUID()
        let snapshot = message
        attempt = identity
        failure = false
        task = Task {
            defer { if attempt == identity { attempt = nil; task = nil } }
            var local: URL?
            defer {
                if let local { try? FileManager.default.removeItem(at: local.deletingLastPathComponent()) }
            }
            do {
                let prepared = try await PulseMediaOpener.scopedDocument(snapshot, client: client)
                local = prepared.url
                guard !Task.isCancelled, attempt == identity, self.source == source, stillOwnsDocument() else { return }
                let end = try await confirmPreview(prepared, client: client, source: source)
                guard !Task.isCancelled, attempt == identity, self.source == source, stillOwnsDocument() else { return }
                let preview = QuickLookTarget(url: prepared.url)
                previewUntil = end
                target = preview
                local = nil
                watchPreview(preview.id, prepared, client: client, source: source)
            } catch {
                if !Task.isCancelled, attempt == identity, self.source == source { failure = true }
            }
        }
    }

    private func confirmPreview(_ reviewed: PulseMediaOpener.ReviewedAttachment, client: PulseAPIClient,
                                source: Source) async throws -> TimeInterval {
        let requestedAt = ProcessInfo.processInfo.systemUptime
        let permission = try await client.confirmDownloadedRoomAttachment(room: source.scope.subject, message: source.message,
            mime: reviewed.mime, length: reviewed.byteLength, digest: reviewed.digest, timeoutCap: 3.5)
        try Task.checkCancellation()
        let now = ProcessInfo.processInfo.systemUptime
        let expiry = [permission, source.expiry.flatMap(PulseFormat.date)].compactMap { $0 }.min()
        let end = min(requestedAt + 8, now + max(0, min(8, expiry?.timeIntervalSinceNow ?? 8)))
        guard now < end else { throw CocoaError(.fileReadNoPermission) }
        return end
    }

    private func watchPreview(_ id: UUID, _ reviewed: PulseMediaOpener.ReviewedAttachment,
                              client: PulseAPIClient, source: Source) {
        previewWatch?.cancel()
        previewWatch = Task {
            while !Task.isCancelled, target?.id == id {
                let delay = max(1, min(4.5, previewUntil - ProcessInfo.processInfo.systemUptime - 3.5))
                do {
                    try await Task.sleep(for: .seconds(delay))
                    guard !Task.isCancelled, target?.id == id, self.source == source else { return }
                    guard stillOwnsDocument(), ProcessInfo.processInfo.systemUptime < previewUntil else {
                        retire(); return
                    }
                    let end = try await confirmPreview(reviewed, client: client, source: source)
                    guard !Task.isCancelled, target?.id == id, self.source == source,
                          stillOwnsDocument(), ProcessInfo.processInfo.systemUptime < previewUntil else { return }
                    previewUntil = end
                } catch {
                    if !Task.isCancelled, target?.id == id { retire(); failure = true }
                    return
                }
            }
        }
    }

    private func stopPreviewWatch() {
        previewWatch?.cancel(); previewWatch = nil; previewUntil = 0
    }

    private func retire() {
        stopPreviewWatch()
        task?.cancel(); task = nil; attempt = nil; failure = false
        if let target {
            session.setTransientReadObscured(target.id, false)
            try? FileManager.default.removeItem(at: target.url.deletingLastPathComponent())
        }
        target = nil
    }
}
