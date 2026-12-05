import UIKit
import UniformTypeIdentifiers
import ImageIO

/// R42 - the system share extension: a thin intake. Reads the shared image
/// or text from the extension context, prepares it with the current chat
/// photo encoding setting, writes one entry into the
/// App Group share-in inbox, and completes. No compose UI, no network, no
/// account access: the main app's conversation picker and durable outbox
/// own every later step. The inbox survives process death; only a durable
/// queue success or the user's explicit Remove consumes an entry.
@objc(ShareViewController)
final class ShareViewController: UIViewController {

    private static let appGroupIdentifier = ChatPhotoQuality.appGroup
    private static let inboxDirectoryName = "share-in"
    /// Mirrors the main app's media ceiling (4,500,000 base64 chars).
    private static let maxPreparedDataUrlLength = 4_500_000
    private static let maxImageSourceBytes = 64 * 1024 * 1024

    // MARK: - Intake

    override func viewDidLoad() {
        super.viewDidLoad()
        let providers = (extensionContext?.inputItems as? [NSExtensionItem] ?? [])
            .flatMap { $0.attachments ?? [] }
        intake(providers: providers)
    }

    private func intake(providers: [NSItemProvider]) {
        // Text first (a share sheet often offers both text + URL); then image.
        if let text = providers.first(where: { $0.hasItemConformingToTypeIdentifier(UTType.plainText.identifier) }) {
            text.loadItem(forTypeIdentifier: UTType.plainText.identifier, options: nil) { [weak self] item, _ in
                let body = (item as? String) ?? (item as? NSURL)?.absoluteString
                self?.finish(text: body)
            }
            return
        }
        if let image = providers.first(where: { $0.hasItemConformingToTypeIdentifier(UTType.image.identifier) }) {
            let type = image.registeredTypeIdentifiers.first { UTType($0)?.conforms(to: .image) == true } ?? UTType.image.identifier
            let quality = ChatPhotoQuality.sharedIntake
            image.loadFileRepresentation(forTypeIdentifier: type) { [weak self] url, _ in
                guard let self else { return }
                if let url { self.finish(imageItem: url as NSURL, quality: quality) }
                else {
                    image.loadItem(forTypeIdentifier: type, options: nil) { [weak self] item, _ in
                        self?.finish(imageItem: item, quality: quality)
                    }
                }
            }
            return
        }
        // Unsupported payload: complete without writing an entry.
        extensionContext?.completeRequest(returningItems: nil, completionHandler: nil)
    }

    private func finish(text: String?) {
        let body = text?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        guard !body.isEmpty else {
            extensionContext?.completeRequest(returningItems: nil, completionHandler: nil)
            return
        }
        store(entry: Entry(kind: "text", text: body, dataUrl: nil, fileName: nil, fileSize: nil,
                           receivedAt: Date().timeIntervalSince1970))
    }

    private func finish(imageItem: NSSecureCoding?, quality: ChatPhotoQuality) {
        guard let jpeg = Self.preparedJPEG(imageItem, quality: quality) else {
            extensionContext?.completeRequest(returningItems: nil, completionHandler: nil)
            return
        }
        store(entry: Entry(kind: "image", text: nil,
            dataUrl: "data:image/jpeg;base64," + jpeg.base64EncodedString(),
            fileName: nil, fileSize: jpeg.count, receivedAt: Date().timeIntervalSince1970))
    }

    /// Decode a bounded thumbnail for provider data/files, not a full-resolution UIImage.
    private static func preparedJPEG(_ item: NSSecureCoding?, quality: ChatPhotoQuality) -> Data? {
        let readOptions = [kCGImageSourceShouldCache: false] as CFDictionary
        let source: CGImageSource?
        if let data = item as? Data {
            guard !data.isEmpty, data.count <= maxImageSourceBytes else { return nil }
            source = CGImageSourceCreateWithData(data as CFData, readOptions)
        } else if let url = item as? URL {
            guard url.isFileURL, let values = try? url.resourceValues(forKeys: [.fileSizeKey]),
                  let size = values.fileSize, size > 0, size <= maxImageSourceBytes else { return nil }
            source = CGImageSourceCreateWithURL(url as CFURL, readOptions)
        } else if let image = item as? UIImage {
            return renderJPEG(image, quality: (image.images?.count ?? 0) > 1 ? .balanced : quality)
        } else {
            return nil
        }
        guard let source else { return nil }
        // This intake still uses the established still-image GIF fallback.
        let kind = CGImageSourceGetType(source).map { $0 as String }
        let output = kind == UTType.gif.identifier ? ChatPhotoQuality.balanced : quality
        let edge = Int(output.maxEdge)
        let options: [CFString: Any] = [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: edge,
            kCGImageSourceShouldCacheImmediately: true,
        ]
        guard let thumbnail = CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary),
              thumbnail.width > 0, thumbnail.height > 0, thumbnail.width <= edge, thumbnail.height <= edge else { return nil }
        return renderJPEG(UIImage(cgImage: thumbnail), quality: output)
    }

    private static func renderJPEG(_ image: UIImage, quality: ChatPhotoQuality) -> Data? {
        let maxSide = max(image.size.width, image.size.height)
        guard maxSide.isFinite, maxSide > 0, image.size.width > 0, image.size.height > 0 else { return nil }
        let scale = min(1, quality.maxEdge / maxSide)
        let targetSize = CGSize(width: max(1, floor(image.size.width * scale)), height: max(1, floor(image.size.height * scale)))
        let format = UIGraphicsImageRendererFormat.default()
        format.scale = 1
        format.opaque = true
        let rendered = UIGraphicsImageRenderer(size: targetSize, format: format).image { context in
            let rect = CGRect(origin: .zero, size: targetSize)
            context.cgContext.setFillColor(UIColor.white.cgColor)
            context.cgContext.fill(rect)
            image.draw(in: rect)
        }
        guard let data = rendered.jpegData(compressionQuality: quality.compression), !data.isEmpty else { return nil }
        // The base64 form must stay under the inbox ceiling; refuse honestly.
        let prefix = "data:image/jpeg;base64,".utf8.count
        guard (data.count + 2) / 3 * 4 + prefix <= maxPreparedDataUrlLength else { return nil }
        return data
    }

    // MARK: - App Group inbox (JSON per entry, atomic publish)

    private struct Entry: Codable {
        let kind: String
        let text: String?
        let dataUrl: String?
        let fileName: String?
        let fileSize: Int?
        let receivedAt: Double
    }

    private func store(entry: Entry) {
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            let saved = Self.write(entry)
            DispatchQueue.main.async {
                if saved {
                    self?.extensionContext?.completeRequest(returningItems: nil, completionHandler: nil)
                } else {
                    self?.extensionContext?.cancelRequest(withError: NSError(
                        domain: "PulseShare", code: 1,
                        userInfo: [NSLocalizedDescriptionKey: "Could not save the share. Please try again."]))
                }
            }
        }
    }

    private static func write(_ entry: Entry) -> Bool {
        guard let container = FileManager.default.containerURL(forSecurityApplicationGroupIdentifier: appGroupIdentifier) else {
            return false
        }
        let dir = container.appendingPathComponent(inboxDirectoryName, isDirectory: true)
        do {
            try FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
            let id = UUID().uuidString
            let encoded = try JSONEncoder().encode(entry)
            // Atomic publish: a process death mid-write never yields a half entry.
            let tmp = dir.appendingPathComponent("\(id).json.tmp")
            let final = dir.appendingPathComponent("\(id).json")
            guard encoded.count <= 5_000_000 else { return false }
            defer { try? FileManager.default.removeItem(at: tmp) }
            try encoded.write(to: tmp, options: .atomic)
            try FileManager.default.moveItem(at: tmp, to: final)
            return true
        } catch {
            return false
        }
    }
}
