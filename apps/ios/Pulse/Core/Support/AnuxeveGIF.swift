import Foundation
import ImageIO
import UniformTypeIdentifiers

/// No image decode, frame allocation or Base64 journal until bounded structural preflight.
enum AnuxeveGIF {
    static let prefix = "data:image/gif;base64,"
    static let maximumBytes = 8 * 1024 * 1024

    static func documentData(_ url: URL) throws -> Data {
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        let handle = try FileHandle(forReadingFrom: url)
        defer { try? handle.close() }
        var data = Data()
        while let block = try handle.read(upToCount: min(32768, maximumBytes - data.count + 1)), !block.isEmpty {
            try Task.checkCancellation()
            guard data.count + block.count <= maximumBytes else { throw CocoaError(.fileReadTooLarge) }
            data.append(block)
        }
        guard let source = imageSource(data), CGImageSourceCreateThumbnailAtIndex(source, 0, [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceThumbnailMaxPixelSize: 420
        ] as CFDictionary) != nil else { throw CocoaError(.fileReadCorruptFile) }
        return data
    }

    static func dataURL(_ data: Data) -> String { prefix + data.base64EncodedString() }

    static func parseDataURL(_ value: String) -> Data? {
        guard value.hasPrefix(prefix), value.utf8.count <= prefix.utf8.count + 4 * ((maximumBytes + 2) / 3),
              let data = Data(base64Encoded: String(value.dropFirst(prefix.count))), frameCount(data) != nil else { return nil }
        return data
    }

    static func imageSource(_ data: Data) -> CGImageSource? {
        guard let count = frameCount(data),
              let source = CGImageSourceCreateWithData(data as CFData, [kCGImageSourceShouldCache: false] as CFDictionary),
              CGImageSourceGetCount(source) == count,
              let type = CGImageSourceGetType(source), type as String == UTType.gif.identifier else { return nil }
        return source
    }

    static func frameCount(_ data: Data) -> Int? {
        guard (14...maximumBytes).contains(data.count),
              let signature = String(bytes: data.prefix(6), encoding: .ascii),
              signature == "GIF87a" || signature == "GIF89a" else { return nil }
        func u(_ i: Int) -> Int { Int(data[data.startIndex + i]) }
        func le(_ i: Int) -> Int { u(i) | u(i + 1) << 8 }
        let width = le(6), height = le(8)
        guard (1...2048).contains(width), (1...2048).contains(height) else { return nil }
        var at = 13, frames = 0
        func palette(_ flags: Int) -> Bool {
            if flags & 128 != 0 { at += 3 * (1 << (1 + (flags & 7))) }
            return at < data.count
        }
        func blocks() -> Bool {
            while at < data.count {
                let length = u(at); at += 1
                if length == 0 { return true }
                at += length
            }
            return false
        }
        guard palette(u(10)) else { return nil }
        while at < data.count {
            let marker = u(at); at += 1
            switch marker {
            case 0x21:
                guard at < data.count else { return nil }
                at += 1
                guard blocks() else { return nil }
            case 0x2c:
                guard data.count - at >= 9 else { return nil }
                let x = le(at), y = le(at + 2), w = le(at + 4), h = le(at + 6), flags = u(at + 8)
                at += 9; frames += 1
                guard w > 0, h > 0, x+w <= width, y+h <= height, frames <= 180,
                      width * height * frames <= 24_000_000, palette(flags) else { return nil }
                at += 1
                guard blocks() else { return nil }
            case 0x3b:
                return frames > 0 && at == data.count ? frames : nil
            default:
                return nil
            }
        }
        return nil
    }
}

extension AnuxeveGIF {
    static func exactPath(_ path: String) -> Bool {
        path.range(of: "^[a-f0-9]{32}\\.gif$", options: .regularExpression) != nil
    }

    static func uploadPath(_ value: String?) -> String? {
        guard var value else { return nil }
        if value.hasPrefix("/api/uploads/") { value.removeFirst("/api/uploads/".count) }
        if exactPath(value) { return "/api/uploads/" + value }
        return value.range(of:"^/api/v2/rooms/[A-Za-z0-9_-]{1,128}/attachments/[a-f0-9]{32}\\?media=gif$",options:.regularExpression) != nil ? value : nil
    }

    static func download(_ path: String, client: PulseAPIClient, room: String) async -> Data? {
        guard uploadPath(path) == path,
              room.range(of: "^[A-Za-z0-9_-]{1,128}$", options: .regularExpression) != nil,
              path.hasPrefix("/api/uploads/") || path.hasPrefix("/api/v2/rooms/\(room)/attachments/"),
              let token = client.authToken, !token.isEmpty,
              let url = URL(string: path, relativeTo: client.baseURL)?.absoluteURL,
              url.scheme == "https", url.host == client.baseURL.host, url.port == client.baseURL.port,
              url.user == nil, url.fragment == nil else { return nil }
        var req = URLRequest(url:url, cachePolicy:.reloadIgnoringLocalCacheData, timeoutInterval:15)
        req.setValue("Bearer "+token, forHTTPHeaderField:"Authorization")
        req.setValue("no-store", forHTTPHeaderField:"Cache-Control")
        let config = URLSessionConfiguration.ephemeral
        config.urlCache = nil
        config.httpCookieStorage = nil
        config.httpShouldSetCookies = false
        config.timeoutIntervalForResource=20
        let network = URLSession(configuration: config, delegate: GIFNoRedirect(), delegateQueue: nil)
        defer { network.invalidateAndCancel() }
        do {
            let (stream, response) = try await network.bytes(for: req)
            guard let response = response as? HTTPURLResponse, response.statusCode == 200,
                  response.mimeType?.lowercased() == "image/gif",
                  response.expectedContentLength <= Int64(maximumBytes) else { return nil }
            var data = Data()
            for try await byte in stream {
                guard !Task.isCancelled, data.count < maximumBytes else { return nil }
                data.append(byte)
            }
            guard !Task.isCancelled else{return nil}
            return frameCount(data) == nil ? nil : data
        } catch { return nil }
    }
}

private final class GIFNoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask, willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}
